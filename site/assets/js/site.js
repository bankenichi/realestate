/* Costa Rica 40-Unit Development — showcase site interactions
   Shared by index.html, blueprints.html and costs.html. No dependencies. */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ── Nav: scrolled state + mobile menu ─────────────────────────────── */
  var nav = document.querySelector(".nav");
  if (nav) {
    var onScroll = function () {
      nav.classList.toggle("scrolled", window.scrollY > 24);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });

    var burger = nav.querySelector(".nav-burger");
    if (burger) {
      burger.addEventListener("click", function () {
        var open = nav.classList.toggle("menu-open");
        burger.setAttribute("aria-expanded", open ? "true" : "false");
      });
      nav.querySelectorAll(".nav-links a").forEach(function (a) {
        a.addEventListener("click", function () {
          nav.classList.remove("menu-open");
          burger.setAttribute("aria-expanded", "false");
        });
      });
    }

    /* mark current page link */
    var page = document.body.getAttribute("data-page");
    if (page) {
      nav.querySelectorAll(".nav-links a[data-nav]").forEach(function (a) {
        if (a.getAttribute("data-nav") === page) {
          a.classList.add("active");
          a.setAttribute("aria-current", "page");
        }
      });
    }
  }

  /* ── Reveal on scroll ──────────────────────────────────────────────── */
  var revealEls = document.querySelectorAll("[data-reveal]");
  if (revealEls.length) {
    if (reduceMotion || !("IntersectionObserver" in window)) {
      revealEls.forEach(function (el) { el.classList.add("in"); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("in");
            io.unobserve(entry.target);
          }
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
      revealEls.forEach(function (el) { io.observe(el); });
    }
  }

  /* ── Background videos: respect reduced motion, pause when off-screen ─ */
  var bgVideos = document.querySelectorAll("video[data-autoplay]");
  if (bgVideos.length) {
    if (reduceMotion) {
      bgVideos.forEach(function (v) { v.removeAttribute("autoplay"); v.pause(); });
    } else if ("IntersectionObserver" in window) {
      var vio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var v = entry.target;
          if (entry.isIntersecting) {
            var p = v.play();
            if (p && p.catch) p.catch(function () {});
          } else if (!v.paused) {
            v.pause();
          }
        });
      }, { threshold: 0.12 });
      bgVideos.forEach(function (v) { vio.observe(v); });
    }
  }

  /* ── Blueprint tabs (blueprints.html) ──────────────────────────────── */
  var tabs = document.querySelectorAll(".seg-tabs button[data-tab]");
  if (tabs.length) {
    var panels = document.querySelectorAll(".bp-panel[data-panel]");
    var activate = function (key, push) {
      if (key !== "A" && key !== "B") key = "A";
      tabs.forEach(function (b) {
        var on = b.getAttribute("data-tab") === key;
        b.classList.toggle("active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute("data-panel") !== key;
      });
      document.body.setAttribute("data-option", key);
      if (push && history.replaceState) {
        history.replaceState(null, "", "#option-" + key.toLowerCase());
      }
    };
    tabs.forEach(function (b) {
      b.addEventListener("click", function () {
        var key = b.getAttribute("data-tab");
        activate(key, true);
        var anchor = document.getElementById("option-" + key.toLowerCase());
        if (!anchor) return;
        try { anchor.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" }); }
        catch (err) { anchor.scrollIntoView(); }
      });
    });
    var fromHash = function () {
      var h = (location.hash || "").toLowerCase().replace(/^#/, "");
      if (h.indexOf("option-b") === 0 || h.indexOf("schedules-b") === 0) return "B";
      if (h.indexOf("option-a") === 0 || h.indexOf("schedules-a") === 0) return "A";
      var q = new URLSearchParams(location.search).get("option");
      return q && q.toUpperCase() === "B" ? "B" : "A";
    };
    /* after a panel is revealed, jump to the anchor the URL asked for (if any) */
    var jumpToHash = function () {
      var h = (location.hash || "").slice(1);
      if (!h) return;
      var el = document.getElementById(h);
      if (!el) return;
      try { el.scrollIntoView({ behavior: "instant", block: "start" }); }
      catch (err) { el.scrollIntoView(); }
    };
    activate(fromHash(), false);
    window.addEventListener("hashchange", function () { activate(fromHash(), false); jumpToHash(); });
    if (location.hash) {
      jumpToHash();
      window.addEventListener("load", function () { activate(fromHash(), false); jumpToHash(); });
    }
  }

  /* ── Lightbox for blueprint SVGs ───────────────────────────────────── */
  var lb = document.getElementById("lightbox");
  if (lb) {
    var lbStage = lb.querySelector(".lb-stage");
    var lbImg = lb.querySelector(".lb-stage img");
    var lbTitle = lb.querySelector(".lb-title");
    var lbSub = lb.querySelector(".lb-sub");
    var lbZoomLabel = lb.querySelector("[data-lb-zoomlabel]");
    var state = { scale: 1, min: 0.6, max: 8, x: 0, y: 0, dragging: false, sx: 0, sy: 0, ox: 0, oy: 0 };
    var lastFocus = null;

    var apply = function () {
      lbImg.style.transform = "translate(" + state.x + "px," + state.y + "px) scale(" + state.scale + ")";
      if (lbZoomLabel) lbZoomLabel.textContent = Math.round(state.scale * 100) + "%";
    };
    var reset = function () { state.scale = 1; state.x = 0; state.y = 0; apply(); };
    var zoomAt = function (factor, clientX, clientY) {
      var next = Math.min(state.max, Math.max(state.min, state.scale * factor));
      if (next === state.scale) return;
      var rect = lbStage.getBoundingClientRect();
      var cx = (clientX === undefined ? rect.left + rect.width / 2 : clientX) - (rect.left + rect.width / 2);
      var cy = (clientY === undefined ? rect.top + rect.height / 2 : clientY) - (rect.top + rect.height / 2);
      var ratio = next / state.scale;
      state.x = cx - (cx - state.x) * ratio;
      state.y = cy - (cy - state.y) * ratio;
      state.scale = next;
      apply();
    };
    var open = function (trigger) {
      var src = trigger.getAttribute("data-lb-src");
      var title = trigger.getAttribute("data-lb-title") || "";
      var sub = trigger.getAttribute("data-lb-sub") || "";
      if (!src) return;
      lastFocus = trigger;
      lbImg.setAttribute("src", src);
      lbImg.setAttribute("alt", title + (sub ? " — " + sub : ""));
      if (lbTitle) lbTitle.textContent = title;
      if (lbSub) lbSub.textContent = sub;
      reset();
      lb.classList.add("open");
      lb.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      lb.querySelector("[data-lb-close]").focus();
    };
    var close = function () {
      lb.classList.remove("open");
      lb.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      state.dragging = false;
      lbStage.classList.remove("dragging");
      if (lastFocus) lastFocus.focus();
    };

    document.querySelectorAll("[data-lb-src]").forEach(function (trigger) {
      trigger.addEventListener("click", function (e) { e.preventDefault(); open(trigger); });
      trigger.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(trigger); }
      });
    });

    lb.querySelectorAll("[data-lb-close]").forEach(function (b) { b.addEventListener("click", close); });
    lb.querySelectorAll("[data-lb-action]").forEach(function (b) {
      b.addEventListener("click", function () {
        var act = b.getAttribute("data-lb-action");
        if (act === "in") zoomAt(1.35);
        else if (act === "out") zoomAt(1 / 1.35);
        else if (act === "reset") reset();
        else if (act === "full") {
          var link = lb.querySelector("[data-lb-open]");
          if (link) window.open(link.getAttribute("href"), "_blank", "noopener");
        }
      });
    });
    /* keep the "open original" link in sync with the current image */
    var lbOpen = lb.querySelector("[data-lb-open]");
    var syncOpen = function () { if (lbOpen && lbImg.getAttribute("src")) lbOpen.setAttribute("href", lbImg.getAttribute("src")); };
    new MutationObserver(syncOpen).observe(lbImg, { attributes: true, attributeFilter: ["src"] });
    window.addEventListener("hashchange", syncOpen);

    lbStage.addEventListener("wheel", function (e) {
      e.preventDefault();
      zoomAt(e.deltaY < 0 ? 1.14 : 1 / 1.14, e.clientX, e.clientY);
    }, { passive: false });
    lbStage.addEventListener("dblclick", function (e) {
      if (state.scale > 1.4) reset(); else zoomAt(2.2, e.clientX, e.clientY);
    });
    lbStage.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      state.dragging = true;
      state.sx = e.clientX; state.sy = e.clientY;
      state.ox = state.x; state.oy = state.y;
      lbStage.classList.add("dragging");
      lbStage.setPointerCapture(e.pointerId);
    });
    lbStage.addEventListener("pointermove", function (e) {
      if (!state.dragging) return;
      state.x = state.ox + (e.clientX - state.sx);
      state.y = state.oy + (e.clientY - state.sy);
      apply();
    });
    var endDrag = function (e) {
      if (!state.dragging) return;
      state.dragging = false;
      lbStage.classList.remove("dragging");
      try { lbStage.releasePointerCapture(e.pointerId); } catch (err) { /* noop */ }
    };
    lbStage.addEventListener("pointerup", endDrag);
    lbStage.addEventListener("pointercancel", endDrag);

    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") { close(); }
      else if (e.key === "+" || e.key === "=") { zoomAt(1.3); }
      else if (e.key === "-") { zoomAt(1 / 1.3); }
      else if (e.key === "0") { reset(); }
      else if (e.key === "ArrowLeft") {
        state.x += 80; apply();
      } else if (e.key === "ArrowRight") {
        state.x -= 80; apply();
      } else if (e.key === "ArrowUp") {
        state.y += 80; apply();
      } else if (e.key === "ArrowDown") {
        state.y -= 80; apply();
      } else if (e.key === "Tab") {
        /* keep focus inside the lightbox while open */
        var focusables = Array.prototype.filter.call(
          lb.querySelectorAll("button, a[href]"),
          function (el) { return el.offsetParent !== null; }
        );
        if (focusables.length) {
          var first = focusables[0], last = focusables[focusables.length - 1];
          if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
          else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
      }
    });
  }

  /* ── Footer year ───────────────────────────────────────────────────── */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
