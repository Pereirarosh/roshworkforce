import { createHmac, timingSafeEqual } from 'node:crypto';

const gmail = 'roshworkforceservices@gmail.com';
const business = 'info@roshworkforceservices.co.uk';
const resend = 'https://api.resend.com';

function reply(status, message, headers = {}) {
  return new Response(message, {
    status,
    headers: { 'Cache-Control': 'no-store', ...headers }
  });
}

function validSignature(headers, raw, secret) {
  const id = headers.get('svix-id');
  const timestamp = headers.get('svix-timestamp');
  const signatures = headers.get('svix-signature');
  if (!id || !timestamp || !signatures || !secret.startsWith('whsec_') ||
      !/^\d{1,12}$/.test(timestamp) || Math.abs(Date.now() / 1000 - Number(timestamp)) > 300) {
    return false;
  }
  const key = Buffer.from(secret.slice(6), 'base64');
  if (!key.length) return false;
  const expected = createHmac('sha256', key).update(id + '.' + timestamp + '.' + raw).digest();
  return signatures.split(/\s+/).some(signature => {
    const [version, value] = signature.split(',');
    if (version !== 'v1' || !value) return false;
    const actual = Buffer.from(value, 'base64');
    return actual.length === expected.length && timingSafeEqual(expected, actual);
  });
}

function address(value) {
  if (typeof value !== 'string') return '';
  const email = (value.match(/<([^<>]+)>\s*$/)?.[1] ?? value).trim();
  return /^[^\s@<>(),;:"\\]+@[^\s@<>(),;:"\\]+\.[^\s@<>(),;:"\\]+$/.test(email) ? email : '';
}

function hasAddress(values, target) {
  return Array.isArray(values) && values.some(value => address(value).toLowerCase() === target);
}

async function receive(path, readKey) {
  const response = await fetch(resend + path, {
    headers: { Authorization: 'Bearer ' + readKey },
    signal: AbortSignal.timeout(10000)
  });
  if (!response.ok) throw new Error('Receiving API returned ' + response.status);
  return response.json();
}

async function copyAttachments(path, readKey) {
  const attachments = [];
  let cursor;
  do {
    const query = new URLSearchParams({ limit: '100' });
    if (cursor) query.set('after', cursor);
    const page = await receive(path + '/attachments?' + query, readKey);
    for (const item of page.data) {
      const url = new URL(item.download_url);
      if (url.protocol !== 'https:' || url.hostname !== 'cdn.resend.app') {
        throw new Error('Unexpected attachment URL');
      }
      const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(15000) });
      if (!response.ok) throw new Error('Attachment download returned ' + response.status);
      attachments.push({
        filename: item.filename || 'attachment',
        content: Buffer.from(await response.arrayBuffer()).toString('base64'),
        ...(item.content_id && item.content_id.length < 128 && { content_id: item.content_id })
      });
    }
    const next = page.data.at(-1)?.id;
    if (page.has_more && (!next || next === cursor)) throw new Error('Missing attachment cursor');
    cursor = page.has_more ? next : undefined;
  } while (cursor);
  return attachments;
}

function escapeHtml(value) {
  const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return value.replace(/[&<>"']/g, char => entities[char]);
}

export default {
  async fetch(request) {
    if (request.method !== 'POST') return reply(405, 'Method not allowed', { Allow: 'POST' });
    const secret = process.env.RESEND_WEBHOOK_SECRET;
    const readKey = process.env.RESEND_INBOUND_API_KEY;
    const sendKey = process.env.RESEND_API_KEY;
    const sender = process.env.ENQUIRY_FROM_EMAIL;
    const inbound = address(process.env.RESEND_INBOUND_ADDRESS).toLowerCase();
    if (!secret || !readKey || !sendKey || !sender || !inbound) return reply(503, 'Webhook not configured');

    const raw = await request.text();
    if (!validSignature(request.headers, raw, secret)) return reply(401, 'Invalid webhook signature');
    let event;
    try {
      event = JSON.parse(raw);
    } catch {
      return reply(400, 'Invalid webhook payload');
    }
    if (event?.type !== 'email.received') return reply(200, 'Ignored');
    const id = event.data?.email_id;
    if (typeof id !== 'string' || !/^[0-9a-f-]{36}$/i.test(id)) return reply(400, 'Invalid email ID');
    if (!hasAddress(event.data.to, inbound)) return reply(200, 'Ignored');

    const path = '/emails/receiving/' + id;
    try {
      const email = await receive(path + '?html_format=cid', readKey);
      const originalFrom = address(email.from);
      if (email.authentication?.dmarc === 'pass' &&
          originalFrom.toLowerCase() === address(sender).toLowerCase() &&
          hasAddress(email.cc, gmail) && email.subject?.startsWith('Website enquiry: ')) {
        return reply(200, 'Form already copied');
      }
      const replyTo = (Array.isArray(email.reply_to) ? email.reply_to.map(address).find(Boolean) : '') || originalFrom;
      const forwardedHeader = 'Forwarded message\nFrom: ' + (email.from || 'Unknown') +
        '\nTo: ' + (Array.isArray(email.to) ? email.to.join(', ') : business) + '\n';
      const attachments = email.attachments?.length ? await copyAttachments(path, readKey) : [];
      const result = await fetch(resend + '/emails', {
        method: 'POST',
        signal: AbortSignal.timeout(15000),
        headers: {
          Authorization: 'Bearer ' + sendKey,
          'Content-Type': 'application/json',
          'Idempotency-Key': 'rosh-inbound/' + id
        },
        body: JSON.stringify({
          from: sender,
          to: [gmail],
          ...(replyTo && { reply_to: replyTo }),
          subject: 'Fwd: ' + (email.subject || '(no subject)').replace(/[\r\n]+/g, ' '),
          ...(email.html ? { html: '<pre>' + escapeHtml(forwardedHeader) + '</pre><hr>' + email.html } : {}),
          ...(email.text || !email.html ? { text: forwardedHeader + '\n' + (email.text || '') } : {}),
          ...(attachments.length && { attachments })
        })
      });
      if (!result.ok) throw new Error('Sending API returned ' + result.status);
      return reply(200, 'Forwarded');
    } catch (error) {
      console.error('Rosh inbound forwarding failed', error.message);
      return reply(502, 'Forwarding failed');
    }
  }
};
