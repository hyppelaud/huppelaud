// Consent-gated tracking.
//   Analytics (Google Analytics 4): loaded only after "analytics" consent.
//   Marketing (Meta Pixel):         loaded only after separate "marketing" consent.
// Nothing from either is loaded, and no cookies are set, before the visitor chooses.
// Withdrawing a consent (footer link "Cookie settings") deletes that tool's cookies and
// reloads the page so the tool is no longer running.
(function () {
  var GA_MEASUREMENT_ID = "G-WFCKFCM5FS";
  var META_PIXEL_ID = "180936360708773";
  var CONSENT_KEY = "huppelaud_analytics_consent";   // GA4 (kept for existing visitors)
  var MARKETING_KEY = "huppelaud_marketing_consent"; // Meta Pixel

  function get(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function set(key, value) { try { localStorage.setItem(key, value); } catch (e) {} }

  // ---------- Cookie helpers ----------
  function expireCookie(name) {
    var host = location.hostname, parts = host.split(".");
    var domains = ["", "; domain=" + host, "; domain=." + host];
    if (parts.length > 2) domains.push("; domain=." + parts.slice(-2).join("."));
    domains.forEach(function (d) {
      document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + d;
    });
  }
  function expireCookiesMatching(test) {
    document.cookie.split(";").forEach(function (c) {
      var name = c.split("=")[0].trim();
      if (name && test(name)) expireCookie(name);
    });
  }

  // ---------- Google Analytics ----------
  function loadGA() {
    if (window.__gaLoaded || GA_MEASUREMENT_ID.indexOf("XXXX") !== -1) return;
    window.__gaLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GA_MEASUREMENT_ID, { anonymize_ip: true });
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_MEASUREMENT_ID;
    document.head.appendChild(script);
  }
  function revokeGA() {
    window["ga-disable-" + GA_MEASUREMENT_ID] = true;
    expireCookiesMatching(function (n) { return n === "_ga" || n.indexOf("_ga_") === 0 || n === "_gid" || n === "_gat"; });
  }

  // Fire a custom GA4 event; no-op until consent is granted and GA has loaded.
  window.hlTrack = function (eventName, params) {
    if (window.gtag) window.gtag("event", eventName, params || {});
  };

  // ---------- Meta Pixel ----------
  // Official Meta Pixel base code, loaded only after marketing consent.
  // Automatic configuration (automatic advanced matching, button/form auto-tracking)
  // is switched off so only the events below are sent, with no personal data.
  function loadMeta() {
    if (window.__metaLoaded) return;
    window.__metaLoaded = true;
    /* eslint-disable */
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    /* eslint-enable */
    window.fbq("set", "autoConfig", false, META_PIXEL_ID);
    window.fbq("init", META_PIXEL_ID);
    window.fbq("track", "PageView");
    initMetaViewContent();
  }
  function revokeMeta() {
    try { if (window.fbq) window.fbq("consent", "revoke"); } catch (e) {}
    expireCookiesMatching(function (n) { return n === "_fbp" || n === "_fbc"; });
  }

  // Send a Meta standard event. Returns true only if it was actually sent
  // (so callers can remember it and never send it twice). eventId is optional.
  window.hlMetaTrack = function (name, params, eventId) {
    if (!window.__metaLoaded || !window.fbq) return false;
    if (eventId) window.fbq("track", name, params || {}, { eventID: eventId });
    else window.fbq("track", name, params || {});
    return true;
  };

  // ViewContent: once per page view, when the fundraising section is on screen.
  function initMetaViewContent() {
    var el = document.querySelector('[data-track-section="fundraiser"]');
    if (!el || window.__metaViewContentSent) return;
    var send = function () {
      if (window.__metaViewContentSent) return;
      window.__metaViewContentSent = true;
      window.hlMetaTrack("ViewContent", { content_name: "Fundraiser", content_category: "Donation" });
    };
    if (!("IntersectionObserver" in window)) { send(); return; }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { send(); observer.disconnect(); }
      });
    }, { threshold: 0.25 });
    observer.observe(el);
  }

  // ---------- GA section + press tracking ----------
  function initSectionTracking() {
    if (window.__sectionTrackingOn) return;
    var sections = document.querySelectorAll("[data-track-section]");
    if (!("IntersectionObserver" in window) || !sections.length) return;
    window.__sectionTrackingOn = true;
    var seen = {};
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var id = entry.target.getAttribute("data-track-section");
        if (entry.isIntersecting && !seen[id]) {
          seen[id] = true;
          window.hlTrack("section_view", { section_id: id });
        }
      });
    }, { threshold: 0.5 });
    sections.forEach(function (section) { observer.observe(section); });
  }

  function initPressLinkTracking() {
    var links = document.querySelectorAll(".press-link");
    links.forEach(function (link) {
      link.addEventListener("click", function () {
        window.hlTrack("press_article_click", {
          outlet: link.getAttribute("data-outlet") || "",
          link_url: link.href
        });
      });
    });
  }

  // ---------- Consent banner ----------
  document.addEventListener("DOMContentLoaded", function () {
    initPressLinkTracking();

    var banner = document.getElementById("cookieConsent");
    var boxA = document.getElementById("cookieAnalytics");
    var boxM = document.getElementById("cookieMarketing");

    function openBanner() {
      if (!banner) return;
      if (boxA) boxA.checked = get(CONSENT_KEY) === "granted";
      if (boxM) boxM.checked = get(MARKETING_KEY) === "granted";
      banner.hidden = false;
    }

    function save(analytics, marketing) {
      var prevA = get(CONSENT_KEY) === "granted", prevM = get(MARKETING_KEY) === "granted";
      set(CONSENT_KEY, analytics ? "granted" : "denied");
      set(MARKETING_KEY, marketing ? "granted" : "denied");
      if (banner) banner.hidden = true;

      // Withdrawal: remove that tool's cookies and reload so it stops running.
      var withdrawn = false;
      if (prevM && !marketing) { revokeMeta(); withdrawn = true; }
      if (prevA && !analytics) { revokeGA(); withdrawn = true; }
      if (withdrawn) { location.reload(); return; }

      if (analytics) { loadGA(); initSectionTracking(); }
      if (marketing) loadMeta();
      document.dispatchEvent(new CustomEvent("hl:consent"));
    }

    var a = get(CONSENT_KEY), m = get(MARKETING_KEY);
    if (a === "granted") { loadGA(); initSectionTracking(); }
    if (m === "granted") loadMeta();
    // Ask if either choice is still open (existing visitors are asked about marketing once).
    if (a === null || m === null) openBanner();

    function on(id, fn) { var el = document.getElementById(id); if (el) el.addEventListener("click", fn); }
    on("cookieAccept", function () { save(true, true); });
    on("cookieDecline", function () { save(false, false); });
    on("cookieSave", function () { save(!!(boxA && boxA.checked), !!(boxM && boxM.checked)); });

    // Footer "Cookie settings" links reopen the banner so consent can be changed or withdrawn.
    document.querySelectorAll("[data-cookie-settings]").forEach(function (el) {
      el.addEventListener("click", openBanner);
    });
  });
})();
