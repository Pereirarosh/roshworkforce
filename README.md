# Rosh Workforce Services

Website source for https://roshwork.vercel.app.

## Build and deploy

The repository root is the Vercel project root. Use the Other framework preset. The root vercel.json serves the generated rosh-site directory and Vercel builds api/enquiry.mjs as a function. No database or package installation is required.

To regenerate the static pages after editing copy, run INDEX_SITE=1 python3 build_site.py. You can set SITE_URL when moving to the business's canonical origin. A build without INDEX_SITE=1 is noindexed for review. Commit the generated HTML with source changes.

## Enquiry email

1. In Resend, verify a sending domain or subdomain owned by the client.
2. In the existing Vercel roshwork project, set RESEND_API_KEY to a domain-scoped sending key and ENQUIRY_FROM_EMAIL to a sender on the verified domain.
3. Redeploy the project. GET /api/enquiry reports whether the two settings are present. Submit an approved test enquiry to verify inbox delivery.

Enquiries go to info@roshworkforceservices.co.uk. The visitor's email is set as Reply-To. Until the two variables are available, visitors can prepare an email draft. No enquiry records are written to a database. Store the Resend key only in server environment variables.

## Gmail copy and inbound forwarding

Website enquiry emails CC roshworkforceservices@gmail.com. The email draft fallback also pre-fills that CC.

For incoming mail, use Resend **Emails → Receiving**. This project handles the standard Receiving event **email.received**.

1. Select a receiving address. Use the address supplied by Resend (an alias on your team's resend.app domain) or a custom inbound subdomain. If an existing mailbox already receives info@roshworkforceservices.co.uk, keep its MX records and forward that address to the selected Receiving address at the current mail provider. If migrating an unused mail domain to Resend, use the exact receiving MX details shown by Resend.
2. In **Resend → Webhooks**, add endpoint **https://roshwork.vercel.app/api/resend-inbound**, subscribe to **email.received**, and copy the signing secret.
3. In **Vercel → roshwork → Settings → Environment Variables → Production**, set the variables below, then redeploy Production. Store credentials as Secret values.

| Variable | Value |
|---|---|
| RESEND_API_KEY | Existing sending key for the verified sender domain |
| ENQUIRY_FROM_EMAIL | The existing verified-domain sender address |
| RESEND_WEBHOOK_SECRET | Signing secret of this webhook, beginning whsec_ |
| RESEND_INBOUND_API_KEY | A separate Full access key from the Resend workspace receiving the messages |
| RESEND_INBOUND_ADDRESS | The exact address that receives the message in Resend, without a display name |

Test the receiving address with a message from a different account before routing the business mailbox. Then test the business mailbox and website form separately. In Resend's webhook activity, a 200 Forwarded response means Resend accepted the outbound copy. Check Gmail for arrival.

The webhook forwards the message and supported attachments, sets Reply-To to the original reply address when available, and uses a Resend idempotency key for retries. Gmail's Send mail as/SMTP is a separate setup for replies from the business address.
