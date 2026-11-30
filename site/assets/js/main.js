/* ==========================================================
   Affiliate Toolkit — site behaviour (no libraries, ~4 KB)
   - Free analytics loader (GoatCounter and/or Google Analytics 4)
   - Affiliate click tracking (every link to /go/... is counted)
   - WhatsApp / Facebook / X / Telegram share buttons + copy link
   - Email sign-up forms (Formspree, Getform, Web3Forms, etc.)
   - Sticky "Buy" bar on mobile, mobile menu, footer year
   Settings come from <meta> tags in each page's <head>,
   which tools/setup.py fills in for you.
   ========================================================== */
(function () {
  "use strict";

  function meta(name) {
    var el = document.querySelector('meta[name="' + name + '"]');
    var v = el ? el.getAttribute("content") : "";
    return v && v.indexOf("__") !== 0 ? v : ""; // ignore unfilled __PLACEHOLDERS__
  }

  /* ---------- 1. Free analytics ---------- */
  var goat = meta("goatcounter");      // e.g. "mysite" -> mysite.goatcounter.com
  var ga4 = meta("ga4");               // e.g. "G-XXXXXXX"

  if (goat) {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://gc.zgo.at/count.js";
    s.setAttribute("data-goatcounter", "https://" + goat + ".goatcounter.com/count");
    document.head.appendChild(s);
  }
  if (ga4) {
    var g = document.createElement("script");
    g.async = true;
    g.src = "https://www.googletagmanager.com/gtag/js?id=" + ga4;
    document.head.appendChild(g);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", ga4);
  }

  function track(name, label) {
    try {
      if (window.goatcounter && window.goatcounter.count) {
        window.goatcounter.count({ path: name + "/" + label, title: label, event: true });
      }
      if (window.gtag) {
        window.gtag("event", name, { event_label: label, page_path: location.pathname });
      }
    } catch (e) { /* never block a click */ }
  }

  /* ---------- 2. Affiliate click tracking ---------- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a") : null;
    if (!a) return;
    var href = a.getAttribute("href") || "";
    if (href.indexOf("/go/") !== -1 || a.hasAttribute("data-track")) {
      var label = a.getAttribute("data-track") || href.replace(/.*\/go\//, "").replace(/\/$/, "");
      track("affiliate-click", label + "@" + location.pathname);
    }
  });

  /* ---------- 3. Share buttons ---------- */
  var pageUrl = encodeURIComponent(location.href.split("#")[0]);
  var pageTitle = encodeURIComponent(document.title);
  var shareLinks = {
    whatsapp: "https://wa.me/?text=" + pageTitle + "%20" + pageUrl,
    facebook: "https://www.facebook.com/sharer/sharer.php?u=" + pageUrl,
    x: "https://twitter.com/intent/tweet?text=" + pageTitle + "&url=" + pageUrl,
    telegram: "https://t.me/share/url?url=" + pageUrl + "&text=" + pageTitle,
    pinterest: "https://pinterest.com/pin/create/button/?url=" + pageUrl + "&description=" + pageTitle
  };
  document.querySelectorAll("[data-share]").forEach(function (el) {
    var net = el.getAttribute("data-share");
    if (net === "copy") {
      el.addEventListener("click", function () {
        var done = function () { el.textContent = "Link copied ✔"; };
        if (navigator.clipboard) navigator.clipboard.writeText(decodeURIComponent(pageUrl)).then(done);
        else { prompt("Copy this link:", decodeURIComponent(pageUrl)); }
        track("share", "copy");
      });
    } else if (shareLinks[net]) {
      el.setAttribute("href", shareLinks[net]);
      el.setAttribute("target", "_blank");
      el.setAttribute("rel", "noopener");
      el.addEventListener("click", function () { track("share", net); });
    }
  });

  /* ---------- 4. WhatsApp chat buttons ---------- */
  var wa = meta("whatsapp"); // digits only, with country code, e.g. 231770000000
  document.querySelectorAll("[data-whatsapp]").forEach(function (el) {
    if (!wa) { el.style.display = "none"; return; }
    var msg = el.getAttribute("data-whatsapp") || "Hi! I saw your website and have a question.";
    el.setAttribute("href", "https://wa.me/" + wa + "?text=" + encodeURIComponent(msg));
    el.setAttribute("target", "_blank");
    el.setAttribute("rel", "noopener");
    el.addEventListener("click", function () { track("whatsapp-chat", location.pathname); });
  });

  /* ---------- 5. Email sign-up forms ---------- */
  var endpoint = meta("form-endpoint");
  document.querySelectorAll("form[data-optin]").forEach(function (form) {
    var msg = form.parentNode.querySelector(".msg");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.querySelector(".hp input") && form.querySelector(".hp input").value) return; // bot trap
      if (!endpoint) {
        if (msg) msg.textContent = "Sign-up is not connected yet (owner: add your free form endpoint in tools/setup.py).";
        return;
      }
      var data = new FormData(form);
      data.append("page", location.pathname);
      fetch(endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          if (msg) msg.textContent = form.getAttribute("data-success") || "You're in! Check your inbox.";
          track("email-signup", location.pathname);
          var next = form.getAttribute("data-redirect");
          if (next) setTimeout(function () { location.href = next; }, 900);
        })
        .catch(function () { if (msg) msg.textContent = "Something went wrong. Please try again."; });
    });
  });

  /* ---------- 6. Sticky buy bar on mobile ---------- */
  var sticky = document.querySelector(".sticky-cta");
  if (sticky) {
    window.addEventListener("scroll", function () {
      sticky.classList.toggle("show", window.scrollY > 600);
    }, { passive: true });
  }

  /* ---------- 6b. Click-to-play YouTube (nothing loads from YouTube until clicked) ---------- */
  document.querySelectorAll(".yt-facade[data-yt]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(btn.dataset.yt) + "?autoplay=1&rel=0";
      f.title = btn.dataset.title || "YouTube video";
      f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";
      f.allowFullscreen = true;
      f.referrerPolicy = "strict-origin-when-cross-origin";
      btn.replaceWith(f);
    });
  });

  /* ---------- 7. Mobile menu + footer year ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
