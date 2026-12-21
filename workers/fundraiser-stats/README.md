# Fundraiser stats worker

Tracks live donor count + total raised for /fundraiser, from Stripe webhooks
plus manual entries for direct bank transfers.

## Deploy

```
cd workers/fundraiser-stats
npx wrangler deploy
npx wrangler secret put STRIPE_WEBHOOK_SECRET
npx wrangler secret put ADMIN_SECRET
```

`ADMIN_SECRET` can be any long random string — generate one with
`openssl rand -hex 32`. Keep it private; it authorizes manual edits.

After the first deploy, wrangler prints the worker's URL
(`https://huppelaud-fundraiser-stats.<your-subdomain>.workers.dev`).
Put that URL into `/fundraiser/index.html`'s `STATS_URL` constant.

## Stripe webhook setup

1. Stripe Dashboard → Developers → Webhooks → Add endpoint.
2. Endpoint URL: `https://<worker-url>/webhook`
3. Events to send: `checkout.session.completed`
4. Copy the "Signing secret" shown after creating it, and set it with
   `npx wrangler secret put STRIPE_WEBHOOK_SECRET`.

This only needs to be done once — it will catch all three donation tiers'
Payment Links automatically, since they all point at the same Stripe account.

## Recording a direct bank transfer

When you see a donation come in via LHV that didn't go through Stripe:

```
curl -X POST https://<worker-url>/admin/add \
  -H "Authorization: Bearer <ADMIN_SECRET>" \
  -H "Content-Type: application/json" \
  -d '{"donorCount": 1, "amountEur": 50}'
```

## Campaign setup (fundraiser.js, /10)

1. Stripe: create a Payment Link with "Customers choose what to pay" (EUR) and
   paste it into `chooseAmountLink` in `/fundraiser.js`. It serves custom
   amounts; until then those show bank transfer details.
2. Stripe: on every one-time donation link, set "After payment" to redirect to
   `https://huppelaud.eu/10/aitah/?session_id={CHECKOUT_SESSION_ID}`.
3. Redeploy this worker (`npx wrangler deploy`) to add `GET /confirmed`.
4. Stripe: enable Apple Pay / Google Pay under Settings, Payment methods.

Campaign tags reach Stripe as `utm_*` and `client_reference_id`.
