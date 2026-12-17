// Ocala Hair Replacement | small, dependency-free site script.

(function () {
  // Mobile menu
  var btn = document.querySelector(".menu-btn");
  var nav = document.getElementById("mobile-nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? "Close" : "Menu";
    });
  }

  // Before / after slider
  document.querySelectorAll(".compare").forEach(function (el) {
    var range = el.querySelector("input[type=range]");
    if (!range) return;
    var set = function () { el.style.setProperty("--pos", range.value + "%"); };
    range.addEventListener("input", set);
    set();
  });

  // Footer year
  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();

// Tally consultation form embed (form dbAAQD, notifications go to Vernon)
(function () {
  var d = document, w = "https://tally.so/widgets/embed.js";
  var v = function () {
    if (typeof Tally !== "undefined") Tally.loadEmbeds();
    else d.querySelectorAll("iframe[data-tally-src]:not([src])").forEach(function (e) { e.src = e.dataset.tallySrc; });
  };
  if (typeof Tally !== "undefined") v();
  else { var s = d.createElement("script"); s.src = w; s.onload = v; s.onerror = v; d.body.appendChild(s); }
})();
