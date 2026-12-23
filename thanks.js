// Reports a completed donation only after our Worker has seen Stripe's
// signed "paid" webhook for this Checkout Session. Visiting the page is not enough.
// GA4 gets "purchase"; Meta gets "Donate" (value + EUR only, no donor data).
// Each is sent at most once per payment, and only if that tool's consent was granted.
(function () {
  var id = new URLSearchParams(location.search).get("session_id") || "";
  try {
    if (id) sessionStorage.setItem("hl_session", id);   // survives the URL clean-up below
    else id = sessionStorage.getItem("hl_session") || "";
  } catch (e) {}
  // Keep the Checkout Session id out of the page URL that analytics tools record.
  if (location.search) { try { history.replaceState(null, "", location.pathname); } catch (e) {} }
  if (!/^cs_[A-Za-z0-9_]{10,}$/.test(id)) return;

  var GA_KEY = "hl_tracked_" + id, META_KEY = "hl_meta_donate_" + id;
  var tries = 0, confirmed = null, timer = null;

  function sent(key) { try { return !!localStorage.getItem(key); } catch (e) { return false; } }
  function mark(key) { try { localStorage.setItem(key, "1"); } catch (e) {} }

  function report(d) {
    if (window.gtag && !sent(GA_KEY)) {
      window.hlTrack("purchase", { transaction_id: id, value: d.amount, currency: d.currency });
      mark(GA_KEY);
    }
    if (window.hlMetaTrack && !sent(META_KEY)) {
      var ok = window.hlMetaTrack("Donate", { value: d.amount, currency: d.currency, content_name: "Donation" }, "donate_" + id);
      if (ok) mark(META_KEY);
    }
  }

  function check() {
    if (confirmed) { report(confirmed); return; }
    if (sent(GA_KEY) && sent(META_KEY)) return;
    fetch("https://huppelaud-fundraiser-stats.h-ppelaud.workers.dev/confirmed?session_id=" + encodeURIComponent(id))
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { confirmed = d; report(d); })
      .catch(function () { if (++tries < 5) { clearTimeout(timer); timer = setTimeout(check, 2000 * tries); } });
  }
  document.addEventListener("DOMContentLoaded", check);
  // Consent may be given (or changed) on this page.
  document.addEventListener("hl:consent", function () { setTimeout(check, 0); });
})();
