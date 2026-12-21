// Reports a completed donation only after our Worker has seen Stripe's
// signed "paid" webhook for this Checkout Session. Visiting the page is not enough.
(function () {
  var id = new URLSearchParams(location.search).get("session_id") || "";
  if (!/^cs_[A-Za-z0-9_]{10,}$/.test(id)) return;
  var KEY = "hl_tracked_" + id, tries = 0;

  function check() {
    try { if (localStorage.getItem(KEY)) return; } catch (e) {}
    fetch("https://huppelaud-fundraiser-stats.h-ppelaud.workers.dev/confirmed?session_id=" + encodeURIComponent(id))
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) {
        if (!window.gtag) return; // no analytics consent
        window.hlTrack("purchase", { transaction_id: id, value: d.amount, currency: d.currency });
        try { localStorage.setItem(KEY, "1"); } catch (e) {}
      })
      .catch(function () { if (++tries < 5) setTimeout(check, 2000 * tries); });
  }
  document.addEventListener("DOMContentLoaded", check);
  // Consent may be given on this page.
  var accept = document.getElementById("cookieAccept");
  if (accept) accept.addEventListener("click", function () { setTimeout(check, 0); });
})();
