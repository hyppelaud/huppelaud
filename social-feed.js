// Click-to-load Instagram preview for the thank-you page.
// Nothing is requested from Instagram until the visitor presses the button.
(function () {
  var box = document.getElementById("igPreview"), btn = document.getElementById("igLoad");
  if (!box || !btn) return;
  btn.addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = "https://www.instagram.com/huppelaud/embed";
    f.title = box.getAttribute("data-title") || "Instagram";
    f.loading = "lazy";
    f.setAttribute("scrolling", "no");
    f.setAttribute("allowtransparency", "true");
    box.textContent = "";
    box.appendChild(f);
  });
})();
