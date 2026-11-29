// East & West: premium card treatment, used on every page.
// Cards get a refined surface, a light sheen across the banner on hover, and a gentle 3D tilt that follows the pointer.
// They also rise into view once with GSAP ScrollTrigger. Motion is skipped for reduced-motion visitors and
// on touch screens, where tilt does not apply.
// Ticket and plane pattern as its own layer, so it shows on every page including the home page.
(function () {
  function addPattern() {
    var p = document.createElement('div');
    p.className = 'bg-pattern';
    p.setAttribute('aria-hidden', 'true');
    p.style.cssText = 'position:fixed;inset:0;z-index:-2;pointer-events:none;opacity:.1;background-size:240px 240px;background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'240\' height=\'240\' viewBox=\'0 0 240 240\'%3E%3Cg fill=\'none\' stroke=\'%231D9DBC\' stroke-width=\'3\' stroke-linejoin=\'round\' stroke-linecap=\'round\'%3E%3Cpath d=\'M26 52 H150 V72 A10 10 0 0 0 150 92 V112 H26 V92 A10 10 0 0 0 26 72 Z\'/%3E%3Cpath d=\'M112 52 V112\' stroke-dasharray=\'4 8\'/%3E%3Cpath d=\'M160 150 L200 138 L188 128 L182 110 L176 116 L162 110 L154 120 L166 126 L156 134 Z\'/%3E%3C/g%3E%3C/svg%3E");';
    document.body.appendChild(p);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addPattern);
  else addPattern();
})();

(function () {
  var SEL ='.service, .card, .value-card, .region, .feature, .step, .booking-card, .cta';

  var css = [
    SEL.split(',').map(function (s) { return s.trim() + '{position:relative;overflow:hidden;transform-style:preserve-3d;'; }).join('\n') + '}',
    '.service,.card,.value-card,.region,.feature,.step{border:1px solid rgba(11,37,69,.08) !important;box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 24px 50px -30px rgba(11,37,69,.45) !important;transition:box-shadow .4s ease,border-color .4s ease;}',
    '.service:hover,.card:hover,.value-card:hover,.region:hover,.feature:hover,.step:hover{border-color:rgba(29,157,188,.35) !important;box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 40px 70px -34px rgba(11,37,69,.55) !important;}',
    '.service .top::after,.region .top::after{content:"";position:absolute;top:0;bottom:0;width:45%;left:-60%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.35),transparent);transform:skewX(-18deg);transition:left .9s ease;pointer-events:none;}',
    '.service:hover .top::after,.region:hover .top::after{left:120%;}',
    '.service .body,.region .body{position:relative;}',
    '.service .top{box-shadow:inset 0 -1px 0 rgba(255,255,255,.25);}',
    '.cta{box-shadow:0 40px 80px -40px rgba(11,37,69,.7);}',
    '.cta::before{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1px;background:linear-gradient(120deg,rgba(29,157,188,.7),rgba(240,136,99,.5),rgba(29,157,188,.2));-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none;}',
    '.service h3,.card h3,.region .body p{transition:transform .4s ease;}',
    '.service:hover h3{transform:translateZ(18px);}'
  ].join('\n');

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasGsap = !!window.gsap;
  var hasST = !!(window.ScrollTrigger);
  var canHover = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  if (!hasGsap || reduce) return;

  if (hasST) window.gsap.registerPlugin(window.ScrollTrigger);

  // Scroll reveal, once per card.
  var cards = document.querySelectorAll('.service, .card, .value-card, .region, .feature, .step, .booking-card');
  if (hasST) {
    cards.forEach(function (el, i) {
      window.gsap.fromTo(el,
        { opacity: 0, y: 28 },
        {
          opacity: 1, y: 0, duration: 0.9, ease: 'power3.out', delay: (i % 3) * 0.08,
          scrollTrigger: { trigger: el, start: 'top 88%', once: true }
        });
    });
  }

  // Pointer tilt, desktop only.
  if (canHover) {
    cards.forEach(function (el) {
      if (el.classList.contains('booking-card')) return;
      var rx = window.gsap.quickTo(el, 'rotationX', { duration: 0.5, ease: 'power3.out' });
      var ry = window.gsap.quickTo(el, 'rotationY', { duration: 0.5, ease: 'power3.out' });
      window.gsap.set(el, { transformPerspective: 900 });
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - 0.5;
        var py = (e.clientY - r.top) / r.height - 0.5;
        ry(px * 8);
        rx(py * -6);
      });
      el.addEventListener('pointerleave', function () {
        rx(0);
        ry(0);
      });
    });
  }
})();
