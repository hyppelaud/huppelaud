(function () {
  var root = document.documentElement;
  var mq = window.matchMedia("(prefers-color-scheme: dark)");
  var et = (root.lang || "et").slice(0, 2) !== "en";
  var SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';

  function isDark() {
    var t = root.getAttribute("data-theme");
    return t ? t === "dark" : mq.matches;
  }

  var btn = document.createElement("button");
  btn.type = "button";
  btn.className = "theme-toggle";

  function render() {
    var dark = isDark();
    btn.innerHTML = dark ? SUN : MOON;
    var label = dark
      ? (et ? "Lülita heledale teemale" : "Switch to light mode")
      : (et ? "Lülita tumedale teemale" : "Switch to dark mode");
    btn.setAttribute("aria-label", label);
    btn.title = label;
  }

  btn.addEventListener("click", function () {
    var next = isDark() ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (e) {}
    render();
  });

  var onChange = function () { render(); };
  if (mq.addEventListener) mq.addEventListener("change", onChange);

  render();
  document.body.appendChild(btn);
})();
