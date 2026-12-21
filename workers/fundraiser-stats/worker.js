// Tracks fundraiser donations: Stripe sends webhook events here, and the
// fundraiser page polls GET /stats for the live donor count + total raised.
//
// Deploy: npx wrangler deploy   (from this directory)
// Then:   npx wrangler secret put STRIPE_WEBHOOK_SECRET
// Then in the Stripe Dashboard, add a webhook endpoint pointing at
// https://<this-worker's-url>/webhook, subscribed to "checkout.session.completed".

const ALLOWED_ORIGIN = "https://huppelaud.eu";
const STATS_KEY = "stats";
const SEEN_EVENT_PREFIX = "evt:";
const SESSION_PREFIX = "cs:";

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Content-Type": "application/json",
  };
}

async function getStats(kv) {
  const raw = await kv.get(STATS_KEY);
  if (!raw) return { donorCount: 0, totalCents: 0 };
  return JSON.parse(raw);
}

async function verifyStripeSignature(rawBody, sigHeader, secret) {
  if (!sigHeader) return false;
  const parts = Object.fromEntries(
    sigHeader.split(",").map((p) => p.split("=").map((s) => s.trim()))
  );
  const timestamp = parts.t;
  const expectedSig = parts.v1;
  if (!timestamp || !expectedSig) return false;

  const signedPayload = `${timestamp}.${rawBody}`;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sigBuffer = await crypto.subtle.sign(
    "HMAC",
    key,
    new TextEncoder().encode(signedPayload)
  );
  const computedSig = [...new Uint8Array(sigBuffer)]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");

  if (computedSig.length !== expectedSig.length) return false;
  let mismatch = 0;
  for (let i = 0; i < computedSig.length; i++) {
    mismatch |= computedSig.charCodeAt(i) ^ expectedSig.charCodeAt(i);
  }
  return mismatch === 0;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { headers: corsHeaders() });
    }

    if (url.pathname === "/stats" && request.method === "GET") {
      const stats = await getStats(env.FUNDRAISER_KV);
      return new Response(JSON.stringify(stats), { headers: corsHeaders() });
    }

    // Used by /10/aitah/ to confirm a payment before counting a conversion.
    // Returns amount and currency only; no donor data is stored.
    if (url.pathname === "/confirmed" && request.method === "GET") {
      const id = url.searchParams.get("session_id") || "";
      const raw = id.startsWith("cs_") ? await env.FUNDRAISER_KV.get(SESSION_PREFIX + id) : null;
      return new Response(raw || "{}", { status: raw ? 200 : 404, headers: corsHeaders() });
    }

    if (url.pathname === "/webhook" && request.method === "POST") {
      const rawBody = await request.text();
      const sigHeader = request.headers.get("stripe-signature");
      const valid = await verifyStripeSignature(
        rawBody,
        sigHeader,
        env.STRIPE_WEBHOOK_SECRET
      );
      if (!valid) {
        return new Response("Invalid signature", { status: 400 });
      }

      const event = JSON.parse(rawBody);

      if (event.type === "checkout.session.completed") {
        const session = event.data.object;
        if (session.payment_status === "paid") {
          // Dedupe: Stripe can redeliver the same event.
          const seenKey = SEEN_EVENT_PREFIX + event.id;
          const alreadySeen = await env.FUNDRAISER_KV.get(seenKey);
          if (!alreadySeen) {
            const stats = await getStats(env.FUNDRAISER_KV);
            stats.donorCount += 1;
            stats.totalCents += session.amount_total || 0;
            await env.FUNDRAISER_KV.put(STATS_KEY, JSON.stringify(stats));
            await env.FUNDRAISER_KV.put(
              SESSION_PREFIX + session.id,
              JSON.stringify({ amount: (session.amount_total || 0) / 100, currency: (session.currency || "eur").toUpperCase() }),
              { expirationTtl: 60 * 60 * 24 * 7 }
            );
            // Keep the dedupe marker for 30 days — plenty longer than Stripe's retry window.
            await env.FUNDRAISER_KV.put(seenKey, "1", {
              expirationTtl: 60 * 60 * 24 * 30,
            });
          }
        }
      }

      return new Response("ok", { status: 200 });
    }

    // Manual entry for donations that don't go through Stripe (e.g. direct
    // bank transfers). Protect with a long random ADMIN_SECRET you set via
    // `npx wrangler secret put ADMIN_SECRET`. Call with:
    //   curl -X POST https://<worker-url>/admin/add \
    //     -H "Authorization: Bearer <ADMIN_SECRET>" \
    //     -H "Content-Type: application/json" \
    //     -d '{"donorCount": 1, "amountEur": 50}'
    if (url.pathname === "/admin/add" && request.method === "POST") {
      const auth = request.headers.get("authorization") || "";
      const token = auth.replace(/^Bearer\s+/i, "");
      if (!env.ADMIN_SECRET || token !== env.ADMIN_SECRET) {
        return new Response("Unauthorized", { status: 401 });
      }
      const body = await request.json();
      const addDonors = Number(body.donorCount) || 0;
      const addEur = Number(body.amountEur) || 0;
      if (addDonors <= 0 && addEur <= 0) {
        return new Response("Nothing to add", { status: 400 });
      }
      const stats = await getStats(env.FUNDRAISER_KV);
      stats.donorCount += addDonors;
      stats.totalCents += Math.round(addEur * 100);
      await env.FUNDRAISER_KV.put(STATS_KEY, JSON.stringify(stats));
      return new Response(JSON.stringify(stats), { headers: corsHeaders() });
    }

    return new Response("Not found", { status: 404 });
  },
};
