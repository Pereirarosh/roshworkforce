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
