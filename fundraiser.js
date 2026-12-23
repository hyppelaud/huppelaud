// Fundraiser used on the homepage (#toeta) and on /10. Loaded after analytics.js.
(function () {
  var CONFIG = {
    // Goal is the TOTAL including Skaala's match; baseline = 1955 € received in 2026 (donations + Skaala grant); the last 2 x 10 € (Nov, Dec) are counted once, not yet doubled by Skaala.
    goal: 30000,
    baseline: 1955,
    // Skaala 1:1 match. cap: set in euros only if the agreement has one.
    match: { deadline: "2027-01-31T23:59:59+02:00", deadlineDay: "2027-01-31", cap: null },
    costPerParticipant: 200,
    minAmount: 5,
    links: {
      25: "https://donate.stripe.com/eVqbJ15L9g66bKWa7k7Zu04",
      50: "https://donate.stripe.com/cNi00jehF7zA9COdjw7Zu06",
      100: "https://donate.stripe.com/9B67sLflJaLMbKWfrE7Zu05"
    },
    // Stripe Payment Link with "Customers choose what to pay". It serves every
    // amount without its own link (custom amounts). Empty = bank transfer only.
    chooseAmountLink: "https://donate.stripe.com/cNi00j2yX6vweX8djw7Zu07",
    statsUrl: "https://huppelaud-fundraiser-stats.h-ppelaud.workers.dev/stats"
  };

  var root = document.getElementById("toeta");
  if (!root) return;
  var lang = document.documentElement.lang === "en" ? "en" : "et";
  var $ = function (id) { return document.getElementById(id); };
  var track = function (name, params) { if (window.hlTrack) window.hlTrack(name, params); };

  function money(n) {
    var s = n.toLocaleString(lang === "et" ? "et-EE" : "en-GB", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 });
    return lang === "et" ? s + "\u00a0€" : "€" + s;
  }

  var T = {
    et: {
      sum: function (n) { return money(n) + " sinult + " + money(n) + " juurde"; },
      total: function (n) { return "Kokku " + money(n); },
      solo: function (n) { return "Sinu toetus " + money(n); },
      note: function (n, total) {
        var cost = CONFIG.costPerParticipant;
        if (total >= cost * 2) return "Katab " + Math.floor(total / cost) + " noore osalemise!";
        if (total >= cost) return "Ühe noore osalemine on täielikult kaetud!";
        if (total === cost / 4) return "See katab veerandi ühe noore osaluskulust.";
        if (total === cost / 2) return "See katab poole ühe noore osaluskulust.";
        return "See katab " + Math.round(total / cost * 100) + "% ühe noore osaluskulust.";
      },
      cta: function () { return "Anna meile hoogu →"; },
      ctaEmpty: "Sisesta summa",
      emptyNote: "Skaala lisab sama palju juurde.",
      trust: "Turvaline ühekordne toetus Stripe’i kaudu",
      trustBank: "Selle summa saad praegu toetada pangaülekandega.",
      bad: "Sisesta vähemalt " + CONFIG.minAmount + " € (näiteks 12,50).",
      days: function (d) { return d === 0 ? "Viimane päev" : d + (d === 1 ? " päev jäänud" : " päeva jäänud"); },
      pct: function (p) { return p + "% eesmärgist"; },
      donors: function (n) { return n + (n === 1 ? " toetaja" : " toetajat"); },
      funded: function (n) { return "Kogutud summa katab juba " + n + " noore osalemise."; },
      over: "Kampaania on lõppenud"
    },
    en: {
      sum: function (n) { return money(n) + " from you + " + money(n) + " on top"; },
      total: function (n) { return money(n) + " in total"; },
      solo: function (n) { return "Your donation " + money(n); },
      note: function (n, total) {
        var cost = CONFIG.costPerParticipant;
        if (total >= cost * 2) return "Covers " + Math.floor(total / cost) + " young people’s places!";
        if (total >= cost) return "One young person’s place is fully covered!";
        if (total === cost / 4) return "That covers a quarter of one young person’s place.";
        if (total === cost / 2) return "That covers half of one young person’s place.";
        return "That covers " + Math.round(total / cost * 100) + "% of one young person’s place.";
      },
      cta: function () { return "Give us a boost →"; },
      ctaEmpty: "Enter an amount",
      emptyNote: "Skaala adds the same amount.",
      trust: "Secure one-time donation via Stripe",
      trustBank: "For now, this amount can be donated by bank transfer.",
      bad: "Enter at least €" + CONFIG.minAmount + " (for example 12.50).",
      days: function (d) { return d === 0 ? "Last day" : d + (d === 1 ? " day left" : " days left"); },
      pct: function (p) { return p + "% of the goal"; },
      donors: function (n) { return n + (n === 1 ? " donor" : " donors"); },
      funded: function (n) { return "The total so far already covers " + n + " young people’s participation."; },
      over: "The campaign has ended"
    }
  }[lang];

  var matching = Date.now() <= Date.parse(CONFIG.match.deadline);

  // ---- Attribution (campaign tags only, kept for this tab) ----
  var UTM = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
  var attribution = {};
  try { attribution = JSON.parse(sessionStorage.getItem("hl_utm")) || {}; } catch (e) {}
  var query = new URLSearchParams(location.search);
  if (UTM.some(function (k) { return query.get(k); })) {
    attribution = {};
    UTM.forEach(function (k) {
      var v = (query.get(k) || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 60);
      if (v) attribution[k] = v;
    });
    try { sessionStorage.setItem("hl_utm", JSON.stringify(attribution)); } catch (e) {}
  }

  function checkoutUrl(amount) {
    var url = CONFIG.links[amount] || "";
    var params = new URLSearchParams();
    if (!url && CONFIG.chooseAmountLink) {
      url = CONFIG.chooseAmountLink;
      params.set("__prefilled_amount", String(Math.round(amount * 100)));
    }
    if (!url) return "";
    params.set("locale", lang);
    var ref = ["hl", location.pathname.indexOf("/10") !== -1 ? "10" : "home",
      attribution.utm_source, attribution.utm_campaign, attribution.utm_content].filter(Boolean).join("_");
    params.set("client_reference_id", ref.slice(0, 200));
    UTM.forEach(function (k) { if (attribution[k]) params.set(k, attribution[k]); });
    return url + "?" + params.toString();
  }

  // ---- Amount selector ----
  var buttons = Array.prototype.slice.call(root.querySelectorAll(".fr-amount"));
  var custom = $("frCustom"), input = $("frCustomInput"), error = $("frError");
  var cta = $("frCta"), bank = $("frBank"), body = $("frImpactBody");
  var selected = "25";

  function parse(value) {
    var v = value.replace(/[\s€]/g, "");
    if (!/^\d{1,6}([.,]\d{0,2})?$/.test(v)) return 0;
    var n = Number(v.replace(",", "."));
    return n >= CONFIG.minAmount ? n : 0;
  }
  function amount() { return selected === "custom" ? parse(input.value) : Number(selected); }

  function render(animate) {
    var n = amount();
    var url = n ? checkoutUrl(n) : "";
    if (n) {
      var matched = matching ? (CONFIG.match.cap ? Math.min(n, CONFIG.match.cap) : n) : 0;
      $("frSum").textContent = matching ? T.sum(n) : "";
      $("frTotal").textContent = matching ? T.total(n + matched) : T.solo(n);
      $("frNote").textContent = T.note(n, n + matched);
    } else {
      $("frSum").textContent = T.ctaEmpty;
      $("frTotal").textContent = matching ? "2×" : "—";
      $("frNote").textContent = matching ? T.emptyNote : "";
    }
    body.classList.toggle("fr-dim", !n);
    cta.textContent = n ? T.cta(n) : T.ctaEmpty;
    cta.href = url || "#frBank";
    $("frTrust").textContent = n && !url ? T.trustBank : T.trust;
    if (animate && n) {
      body.classList.remove("fr-pop");
      void body.offsetWidth;
      body.classList.add("fr-pop");
    }
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      selected = b.getAttribute("data-amount");
      buttons.forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
      custom.hidden = selected !== "custom";
      error.hidden = true;
      if (selected === "custom") input.focus({ preventScroll: true });
      else track("donation_amount_selected", { value: Number(selected), currency: "EUR" });
      render(true);
      onScroll();
    });
  });

  input.addEventListener("input", function () { error.hidden = true; render(true); });
  input.addEventListener("change", function () {
    var n = parse(input.value);
    if (n) track("donation_custom_amount", { value: n, currency: "EUR" });
    else if (input.value) { error.textContent = T.bad; error.hidden = false; }
  });

  function go(e) {
    var n = amount();
    if (!n) {
      e.preventDefault();
      error.textContent = T.bad; error.hidden = false;
      input.focus();
      return;
    }
    if (!checkoutUrl(n)) {
      e.preventDefault();
      bank.open = true;
      bank.scrollIntoView({ block: "nearest", behavior: "smooth" });
      track("donation_bank_details_shown", { value: n, currency: "EUR" });
      return;
    }
    // Same tab on purpose: in-app browsers often break new windows.
    track("begin_checkout", { value: n, currency: "EUR" });
    // Meta InitiateCheckout: sent when the visitor proceeds to Stripe (not a completed donation).
    if (window.hlMetaTrack && Date.now() - (window.__lastCheckoutAt || 0) > 3000) {
      if (window.hlMetaTrack("InitiateCheckout", { value: n, currency: "EUR", content_name: "Donation" }, "ic_" + Date.now())) window.__lastCheckoutAt = Date.now();
    }
  }
  cta.addEventListener("click", go);
  $("frForm").addEventListener("submit", function (e) { e.preventDefault(); cta.click(); });
  input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); input.blur(); cta.click(); } });

  root.querySelectorAll(".fr-copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var done = function () { b.classList.add("copied"); setTimeout(function () { b.classList.remove("copied"); }, 1500); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.getAttribute("data-copy")).then(done, function () {});
    });
  });

  // ---- Countdown (calendar days in Europe/Tallinn) ----
  function daysLeft() {
    var today = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Tallinn", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
    return Math.round((Date.parse(CONFIG.match.deadlineDay) - Date.parse(today)) / 86400000);
  }
  function tick() {
    var was = matching;
    matching = Date.now() <= Date.parse(CONFIG.match.deadline);
    var text = matching ? T.days(daysLeft()) : T.over;
    $("frDays").textContent = text;
    $("frDaysPill").textContent = text;
    $("frDaysPill").hidden = false;
    $("frMatchLine").hidden = !matching;
    if (was !== matching) render(false);
  }

  // ---- Progress (real data only; hidden if the stats can't be read) ----
  fetch(CONFIG.statsUrl)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (s) {
      var eur = Math.round((s.totalCents || 0) / 100);
      var matched = CONFIG.match.cap ? Math.min(eur, CONFIG.match.cap) : eur;
      var total = CONFIG.baseline + eur + matched;
      var pct = total / CONFIG.goal * 100;
      $("frRaised").textContent = money(total);
      $("frPercent").textContent = T.pct(pct > 0 && pct < 1 ? "<1" : Math.floor(pct));
      $("frBar").setAttribute("aria-valuenow", String(Math.min(100, Math.round(pct))));
      $("frFill").style.width = Math.min(100, pct) + "%";
      // Donor count stays hidden until the total is a couple of hundred euros.
      $("frDonors").textContent = eur >= 200 ? T.donors(s.donorCount) : "";
      var people = Math.floor(total / CONFIG.costPerParticipant);
      if (people >= 1) { $("frFunded").textContent = T.funded(people); $("frFunded").hidden = false; }
    })
    .catch(function () { $("frProgress").classList.add("fr-progress--no-stats"); });

  tick();
  setInterval(tick, 60000);
  render(false);

  // ---- Sticky mobile CTA ----
  var sticky = $("frSticky"), cookie = $("cookieConsent"), past = false, typing = false;
  function updateSticky() {
    if (!sticky) return;
    var show = past && !typing && !(cookie && !cookie.hidden);
    sticky.hidden = !show;
    document.body.classList.toggle("fr-has-sticky", show);
  }
  function onScroll() {
    past = cta.getBoundingClientRect().bottom < 0;
    var box = $("frForm").getBoundingClientRect();
    document.body.classList.toggle("fr-form-visible", box.top < window.innerHeight && box.bottom > 0);
    updateSticky();
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  document.addEventListener("focusin", function (e) { typing = /INPUT|TEXTAREA/.test(e.target.tagName); updateSticky(); });
  document.addEventListener("focusout", function () { typing = false; updateSticky(); });
  if (cookie) new MutationObserver(updateSticky).observe(cookie, { attributes: true });

  function toForm(behavior) {
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    root.scrollIntoView({ behavior: reduce ? "instant" : behavior, block: "start" });
  }
  if (sticky) sticky.addEventListener("click", function (e) { e.preventDefault(); toForm("smooth"); });

  // Fresh loads of /#toeta: land on the form even if the page shifts while loading.
  if (location.hash === "#toeta") {
    var touched = false;
    ["touchstart", "wheel", "keydown"].forEach(function (ev) { window.addEventListener(ev, function () { touched = true; }, { once: true, passive: true }); });
    toForm("instant");
    window.addEventListener("load", function () { if (!touched) toForm("instant"); });
  }
  onScroll();
})();
