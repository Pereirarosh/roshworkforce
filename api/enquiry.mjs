const services = new Map([
  ['staffing', 'Recruitment & staffing'],
  ['security', 'Private security'],
  ['facilities', 'Facilities support'],
  ['multiple', 'Multiple services or general enquiry']
]);
const recipient = 'info@roshworkforceservices.co.uk';

function reply(status, fields, headers = {}) {
  return Response.json(fields, {
    status, headers: { 'Cache-Control': 'no-store', ...headers }
  });
}

export default {
  async fetch(request) {
    const apiKey = process.env.RESEND_API_KEY;
    const sender = process.env.ENQUIRY_FROM_EMAIL;
    if (request.method === 'GET') return reply(200, { enabled: Boolean(apiKey && sender) });
    if (request.method !== 'POST') {
      return reply(405, { error: 'Method not allowed.' }, { Allow: 'GET, POST' });
    }
    if (request.headers.get('origin') !== new URL(request.url).origin) {
      return reply(403, { error: 'Submit your enquiry from the Rosh website.' });
    }
    if (request.headers.get('content-type')?.split(';')[0].trim() !== 'application/json') {
      return reply(415, { error: 'Unsupported submission format.' });
    }
    const raw = await request.text();
    if (Buffer.byteLength(raw) > 12000) {
      return reply(413, { error: 'The enquiry is too long.' });
    }
    let data;
    try {
      data = JSON.parse(raw);
    } catch {
      return reply(400, { error: 'Please check your enquiry and try again.' });
    }
    if (!data || typeof data !== 'object' || data.website) {
      return reply(400, { error: 'Please check your enquiry and try again.' });
    }
    const name = typeof data.name === 'string' ? data.name.trim() : '';
    const email = typeof data.email === 'string' ? data.email.trim() : '';
    const postcode = typeof data.postcode === 'string' ? data.postcode.trim() : '';
    const message = typeof data.message === 'string' ? data.message.trim() : '';
    const service = services.get(data.service);
    if (!name || name.length > 100 || /[\r\n]/.test(name) || email.length > 180 ||
        !/^[^\s@<>(),;:"\\]+@[^\s@<>(),;:"\\]+\.[^\s@<>(),;:"\\]+$/.test(email) ||
        !service || postcode.length > 12 || /[\r\n]/.test(postcode) ||
        !message || message.length > 1000) {
      return reply(400, { error: 'Check your name, email, service and message.' });
    }
    if (!apiKey || !sender) {
      return reply(503, { error: 'Online sending is unavailable. Use the email draft below.' });
    }

    try {
      const result = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { Authorization: 'Bearer ' + apiKey, 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(7000),
        body: JSON.stringify({
          from: sender,
          to: [recipient],
          cc: ['roshworkforceservices@gmail.com'],
          reply_to: email,
          subject: 'Website enquiry: ' + service,
          text: [
            'Name: ' + name, 'Reply email: ' + email, 'Service: ' + service,
            'Site postcode: ' + (postcode || 'Not supplied'), '', message
          ].join('\n')
        })
      });
      if (result.ok) return reply(200, { sent: true });
      console.error('Enquiry delivery failed', result.status);
    } catch (error) {
      console.error('Enquiry provider request failed', error.name);
    }
    return reply(502, { error: 'Your enquiry could not be confirmed. You can use the email draft below.' });
  }
};
