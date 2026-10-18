/* Luxify Nails — quiet motion. Buttons, prices and the booking path are never animated. */
(function () {
  var doc = document.documentElement;
  doc.classList.add("js");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Slow reveals for text and images */
  var revealables = document.querySelectorAll(".reveal, .reveal-img");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealables.forEach(function (el) { io.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add("in"); });
  }

  /* Header tone follows the section underneath it; soft parallax */
  var header = document.querySelector(".header");
  var toned = Array.prototype.slice.call(document.querySelectorAll("[data-tone]"));
  var baseTone = document.body.classList.contains("is-dark") ? "dark" : "light";
  var plx = reduce ? [] : Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var ticking = false;
  function frame() {
    ticking = false;
    var tone = baseTone, probe = 32;
    for (var i = 0; i < toned.length; i++) {
      var r = toned[i].getBoundingClientRect();
      if (r.top <= probe && r.bottom > probe) { tone = toned[i].getAttribute("data-tone"); break; }
    }
    if (header) header.setAttribute("data-tone", tone);
    var vh = window.innerHeight;
    plx.forEach(function (el) {
      var box = el.parentElement.getBoundingClientRect();
      if (box.bottom < -100 || box.top > vh + 100) return;
      var speed = parseFloat(el.getAttribute("data-parallax")) || 0.12;
      var offset = (box.top + box.height / 2 - vh / 2) * -speed;
      el.style.transform = "translate3d(0," + offset.toFixed(1) + "px,0)";
    });
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  frame();

  /* Salon chooser sheet — opens instantly */
  var sheet = document.getElementById("salon-sheet");
  function openSheet(e) {
    if (!sheet) return;
    if (e) e.preventDefault();
    closeMenu();
    if (typeof sheet.showModal === "function") sheet.showModal(); else sheet.setAttribute("open", "");
  }
  document.querySelectorAll("[data-open-sheet]").forEach(function (b) { b.addEventListener("click", openSheet); });
  if (sheet) {
    sheet.querySelectorAll("[data-close-sheet]").forEach(function (b) {
      b.addEventListener("click", function () { sheet.close ? sheet.close() : sheet.removeAttribute("open"); });
    });
    sheet.addEventListener("click", function (e) { if (e.target === sheet && sheet.close) sheet.close(); });
  }

  /* Mobile menu */
  var menu = document.getElementById("menu");
  function closeMenu() { if (menu) { menu.classList.remove("open"); document.body.style.overflow = ""; } }
  document.querySelectorAll("[data-open-menu]").forEach(function (b) {
    b.addEventListener("click", function () { menu.classList.add("open"); document.body.style.overflow = "hidden"; });
  });
  document.querySelectorAll("[data-close-menu]").forEach(function (b) { b.addEventListener("click", closeMenu); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenu(); });

  /* Hero video, only if one is configured and motion is welcome */
  var vid = document.querySelector("video[data-src]");
  if (vid && !reduce) {
    vid.src = vid.getAttribute("data-src");
    vid.addEventListener("canplay", function () { vid.play && vid.play().catch(function () {}); }, { once: true });
  }

  /* Today's hours */
  var today = new Date().toLocaleDateString("en-CA", { weekday: "long", timeZone: "America/Toronto" });
  document.querySelectorAll('.hours tr[data-day="' + today + '"]').forEach(function (tr) { tr.classList.add("today"); });

  /* Gallery: tap to reveal on touch, filter by salon */
  var items = document.querySelectorAll(".g-item");
  items.forEach(function (it) {
    it.addEventListener("click", function () {
      var on = !it.classList.contains("show");
      items.forEach(function (o) { o.classList.remove("show"); });
      if (on) it.classList.add("show");
    });
  });
  document.querySelectorAll(".g-filter button").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.getAttribute("data-filter");
      document.querySelectorAll(".g-filter button").forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
      items.forEach(function (it) { it.hidden = !(f === "all" || it.getAttribute("data-loc") === f); });
    });
  });
})();
