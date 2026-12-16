/* East & West — site behaviour. Everything here is progressive: the pages work without it. */
(function () {
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (window.__rv) clearTimeout(window.__rv);

  /* ---------- header: solid after scroll, slides away going down, returns going up ---------- */
  var head = d.querySelector('.site-head');
  if (head) {
    var burger = head.querySelector('.burger'), lastY = window.scrollY, ticking = false;
    var paint = function () {
      var y = window.scrollY, open = head.classList.contains('is-open');
      head.classList.toggle('is-stuck', y > 24);
      if (Math.abs(y - lastY) > 6 || y <= 24) {
        var away = y > lastY && y > 360 && !open;
        head.classList.toggle('is-away', away);
        root.style.setProperty('--head-off', (away || y <= 24) ? '0px' : head.offsetHeight + 'px');
        lastY = y;
      }
      ticking = false;
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(paint); } }, { passive: true });
    paint();
    var setOpen = function (open) {
      head.classList.toggle('is-open', open);
      if (open) head.classList.remove('is-away');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      burger.setAttribute('aria-label', open ? 'סגירת תפריט' : 'פתיחת תפריט');
      root.style.overflow = open ? 'hidden' : '';
    };
    burger.addEventListener('click', function () { setOpen(!head.classList.contains('is-open')); });
    head.querySelectorAll('.site-nav a').forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && head.classList.contains('is-open')) { setOpen(false); burger.focus(); } });
    window.addEventListener('resize', function () { if (window.innerWidth > 1060) setOpen(false); });
  }

  /* ---------- hero photo: fade in over the blurred placeholder; optional slow slideshow ---------- */
  var heroImgs = d.querySelectorAll('.hero-media .slide.is-on img');
  heroImgs.forEach(function (im) {
    if (im.complete && im.naturalWidth) im.classList.add('is-in');
    else im.addEventListener('load', function () { im.classList.add('is-in'); }, { once: true });
  });
  setTimeout(function () { heroImgs.forEach(function (im) { im.classList.add('is-in'); }); }, 3500);

  var slides = d.querySelectorAll('.hero-media .slide');
  if (slides.length > 1 && !reduce) {
    var cur = 0, ticks = d.querySelectorAll('.hero-ticks i');
    var hydrate = function (s) {
      s.querySelectorAll('[data-srcset]').forEach(function (e) { e.srcset = e.getAttribute('data-srcset'); e.removeAttribute('data-srcset'); });
      var im = s.querySelector('img[data-src]');
      if (im) { im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); }
    };
    var go = function (n) {
      var nx = slides[n], im = nx.querySelector('img');
      hydrate(nx);
      var show = function () {
        slides[cur].classList.remove('is-on'); nx.classList.add('is-on'); im.classList.add('is-in');
        if (ticks.length) { ticks[cur].classList.remove('is-on'); ticks[n].classList.add('is-on'); }
        cur = n;
        hydrate(slides[(n + 1) % slides.length]);
      };
      if (im.complete && im.naturalWidth) show(); else im.addEventListener('load', show, { once: true });
    };
    var start = function () {
      setTimeout(function () { hydrate(slides[1]); }, 1500);
      setInterval(function () { if (d.visibilityState === 'visible' && window.scrollY < window.innerHeight * 0.8) go((cur + 1) % slides.length); }, 6500);
    };
    if (d.readyState === 'complete') start(); else window.addEventListener('load', start);
  }

  /* ---------- reveal on scroll (hidden states live in the CSS under .js) ---------- */
  var sel = '.sec-head h2,.split h2,.band h2,.hs-top h2,.plan-copy h2,.sec-head p,.band .wrap>p,.split .lead,.hs-top p,.steps li,' +
            '.split-pic,.g-item,.mosaic .tile,.rail .tile,.ruled li,.hotels li,.faq details,.ways a,.dfacts>div,.keyfacts>div';
  var targets = d.querySelectorAll(sel);
  if ('IntersectionObserver' in window && !reduce) {
    /* A heading starts fully clipped, and a fully clipped box never reports as intersecting,
       so headings are revealed when their parent comes into view. */
    var watched = new Map();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        (watched.get(e.target) || []).forEach(function (t) { t.classList.add('is-in'); });
        io.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0 });
    targets.forEach(function (el) {
      var isTitle = el.tagName === 'H2', seen = isTitle ? el.parentElement : el;
      if (!isTitle) el.style.setProperty('--d', (Math.min(Array.prototype.indexOf.call(el.parentElement.children, el), 5) * 70) + 'ms');
      var list = watched.get(seen) || [];
      list.push(el); watched.set(seen, list);
      io.observe(seen);
    });
  } else {
    targets.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- destination rail: arrows, drag with the mouse, progress line ---------- */
  d.querySelectorAll('.rail').forEach(function (rail) {
    var foot = rail.parentElement.querySelector('.rail-foot');
    var bar = foot && foot.querySelector('.rail-bar i');
    var step = function () { var t = rail.querySelector('.tile'); return t ? t.getBoundingClientRect().width + 14 : 360; };
    var sync = function () {
      var max = rail.scrollWidth - rail.clientWidth, p = max > 0 ? Math.abs(rail.scrollLeft) / max : 0;
      if (bar) { var w = Math.max(12, rail.clientWidth / rail.scrollWidth * 100); bar.style.width = w + '%'; bar.style.insetInlineStart = (p * (100 - w)) + '%'; }
      if (foot) { var b = foot.querySelectorAll('.rail-btn'); if (b.length) { b[0].disabled = p < 0.01; b[1].disabled = p > 0.99; } }
    };
    rail.addEventListener('scroll', sync, { passive: true }); window.addEventListener('resize', sync); sync();
    if (foot) foot.querySelectorAll('.rail-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        var dir = b.getAttribute('data-dir') === 'next' ? 1 : -1, rtl = getComputedStyle(rail).direction === 'rtl';
        rail.scrollBy({ left: dir * (rtl ? -1 : 1) * step() * 2, behavior: reduce ? 'auto' : 'smooth' });
      });
    });
    var down = false, moved = false, sx = 0, sl = 0;
    rail.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse' || e.button !== 0) return; down = true; moved = false; sx = e.clientX; sl = rail.scrollLeft; });
    window.addEventListener('pointermove', function (e) {
      if (!down) return;
      var dx = e.clientX - sx;
      if (!moved && Math.abs(dx) > 6) { moved = true; rail.classList.add('is-drag'); }
      if (moved) rail.scrollLeft = sl - dx;
    });
    window.addEventListener('pointerup', function () { if (!down) return; down = false; setTimeout(function () { rail.classList.remove('is-drag'); }, 0); });
    rail.addEventListener('click', function (e) { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
    rail.addEventListener('dragstart', function (e) { e.preventDefault(); });
  });

  /* ---------- gallery: full-screen viewer ---------- */
  var items = Array.prototype.slice.call(d.querySelectorAll('.g-item'));
  if (items.length && typeof HTMLDialogElement !== 'undefined') {
    var lb = d.createElement('dialog'); lb.className = 'lb'; lb.setAttribute('aria-label', 'תצוגת תמונות');
    lb.innerHTML = '<button class="lb-x" type="button" aria-label="סגירה"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button>' +
      '<button class="lb-nav lb-prev" type="button" aria-label="התמונה הקודמת"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4l8 8-8 8"/></svg></button>' +
      '<div class="lb-stage"></div>' +
      '<button class="lb-nav lb-next" type="button" aria-label="התמונה הבאה"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4l-8 8 8 8"/></svg></button>' +
      '<p class="lb-count" aria-live="polite"></p>';
    d.body.appendChild(lb);
    var stage = lb.querySelector('.lb-stage'), count = lb.querySelector('.lb-count'), at = 0;
    var show = function (n) {
      at = (n + items.length) % items.length;
      var p = items[at].querySelector('picture').cloneNode(true), s = p.querySelector('source'), im = p.querySelector('img');
      if (s) s.setAttribute('sizes', '100vw');
      im.removeAttribute('loading'); im.removeAttribute('style'); im.removeAttribute('width'); im.removeAttribute('height');
      stage.innerHTML = ''; stage.appendChild(p);
      count.textContent = (at + 1) + ' / ' + items.length;
    };
    items.forEach(function (b, i) { b.addEventListener('click', function () { show(i); lb.showModal(); }); });
    lb.querySelector('.lb-x').addEventListener('click', function () { lb.close(); });
    lb.querySelector('.lb-prev').addEventListener('click', function () { show(at - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { show(at + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target === stage) lb.close(); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') show(at + 1); if (e.key === 'ArrowRight') show(at - 1); });
  }

  /* ---------- in-page navigation on destination pages: mark the section in view ---------- */
  var sub = d.querySelector('.subnav');
  if (sub && 'IntersectionObserver' in window) {
    var links = {}, secs = [];
    sub.querySelectorAll('a[href^="#"]').forEach(function (a) { var s = d.getElementById(a.getAttribute('href').slice(1)); if (s) { links[s.id] = a; secs.push(s); } });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        Object.keys(links).forEach(function (k) { links[k].removeAttribute('aria-current'); });
        var a = links[e.target.id]; a.setAttribute('aria-current', 'true');
        var box = a.parentElement; if (box.scrollWidth > box.clientWidth) box.scrollTo({ left: a.offsetLeft - box.clientWidth / 2 + a.offsetWidth / 2, behavior: 'smooth' });
      });
    }, { rootMargin: '-35% 0px -60% 0px' });
    secs.forEach(function (s) { spy.observe(s); });
  }

  /* ---------- page-to-page: a clicked photo tile grows into the next page's hero ---------- */
  d.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('a.tile');
    if (!t || t.pathname === location.pathname || e.metaKey || e.ctrlKey || e.shiftKey || t.target === '_blank') return;
    var im = t.querySelector('img'), hm = d.querySelector('.hero-media');
    if (!im) return;
    if (hm) hm.style.viewTransitionName = 'none';
    im.style.viewTransitionName = 'hero-media';
  });
  window.addEventListener('pageshow', function () {
    d.querySelectorAll('a.tile img').forEach(function (im) { im.style.viewTransitionName = ''; });
    var hm = d.querySelector('.hero-media'); if (hm) hm.style.viewTransitionName = '';
  });

  /* ---------- browsers without speculation rules: fetch the next page on intent ---------- */
  if (!(HTMLScriptElement.supports && HTMLScriptElement.supports('speculationrules'))) {
    var seen = {};
    var warm = function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || a.origin !== location.origin || a.target === '_blank' || seen[a.pathname] || a.pathname === location.pathname) return;
      seen[a.pathname] = 1;
      var l = d.createElement('link'); l.rel = 'prefetch'; l.href = a.href; d.head.appendChild(l);
    };
    d.addEventListener('pointerover', warm, { passive: true });
    d.addEventListener('touchstart', warm, { passive: true });
  }
})();
