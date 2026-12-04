/* East & West: subtle animated background art.
   Soft colour washes plus outlined ticket and plane line-art that drifts slowly with GSAP.
   Skipped entirely when the visitor asks for reduced motion. Pure decoration, aria-hidden. */
(function () {
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var css = [
    '.bg-art{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden;}',
    'main :is(h1,h2,h3,h4,p,li,a,label,span,summary,button,img,.btn){position:relative;z-index:1;}',
    'header,footer{position:relative;z-index:2;}',
    '.bg-art .glow{position:absolute;border-radius:50%;filter:blur(60px);opacity:.5;}',
    '.bg-art .glow.a{width:520px;height:520px;background:#1D9DBC;top:-160px;inset-inline-end:-120px;}',
    '.bg-art .glow.b{width:460px;height:460px;background:#F08863;bottom:-160px;inset-inline-start:-140px;opacity:.35;}',
    '.bg-art .fl{position:absolute;fill:none;stroke:#1D9DBC;stroke-width:2.8;stroke-linejoin:round;stroke-linecap:round;opacity:.42;will-change:transform;}',
    '@media (max-width:760px){.bg-art .fl{opacity:.3;}}'
  ].join('');

  var TICKET = '<path d="M10 30 H130 V48 A9 9 0 0 0 130 66 V84 H10 V66 A9 9 0 0 0 10 48 Z"/><path d="M92 36 V78" stroke-dasharray="4 7"/><path d="M106 56 H122 M106 64 H118"/>';
  var PLANE = '<path d="M70 40 L100 32 L88 22 L82 6 L76 12 L62 6 L54 16 L66 22 L56 30 Z"/>';

  var items = [
    { k: TICKET, x: 4,  y: 10, w: 180, r: -16 },
    { k: PLANE,  x: 82, y: 6,  w: 120, r: 14 },
    { k: TICKET, x: 70, y: 58, w: 160, r: 10 },
    { k: PLANE,  x: 12, y: 66, w: 110, r: -8 },
    { k: PLANE,  x: 44, y: 30, w: 90,  r: 28 },
    { k: TICKET, x: 88, y: 84, w: 130, r: -22 }
  ];

  function build() {
    var style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);

    var layer = document.createElement('div');
    layer.className = 'bg-art';
    layer.setAttribute('aria-hidden', 'true');
    layer.innerHTML = '<div class="glow a"></div><div class="glow b"></div>';

    items.forEach(function (it) {
      var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('class', 'fl');
      svg.setAttribute('viewBox', '0 0 140 90');
      svg.style.width = it.w + 'px';
      svg.style.left = it.x + '%';
      svg.style.top = it.y + '%';
      svg.style.transform = 'rotate(' + it.r + 'deg)';
      svg.innerHTML = it.k;
      layer.appendChild(svg);
    });

    document.body.appendChild(layer);

    if (window.gsap) {
      var icons = layer.querySelectorAll('.fl');
      window.gsap.to(icons, {
        y: function () { return (Math.random() * 60 - 30); },
        x: function () { return (Math.random() * 30 - 15); },
        rotation: function () { return (Math.random() * 12 - 6); },
        duration: function () { return 6 + Math.random() * 4; },
        ease: 'sine.inOut',
        yoyo: true,
        repeat: -1,
        stagger: { each: 0.6, from: 'random' }
      });
      window.gsap.fromTo(layer.querySelectorAll('.glow'), { scale: 0.92 }, { scale: 1.08, duration: 9, ease: 'sine.inOut', yoyo: true, repeat: -1, stagger: 1.5 });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else {
    build();
  }
})();
