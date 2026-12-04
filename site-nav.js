// Shared East & West navigation and editorial design system.
(function(){
'use strict';
var script=document.currentScript;var root=new URL('.',script.src);
var theme=document.createElement('link');theme.rel='stylesheet';theme.href=new URL('premium.css',root).href;theme.id='ew-premium-theme';document.head.appendChild(theme);
var main=document.querySelector('main');if(main){if(!main.id)main.id='main-content';var skip=document.createElement('a');skip.className='ew-skip';skip.href='#'+main.id;skip.textContent='דילוג לתוכן';document.body.insertBefore(skip,document.body.firstChild);}
var nav=document.querySelector('header nav');var btn=document.querySelector('.menu-toggle');
if(nav){nav.id='ew-main-nav';nav.setAttribute('aria-label','תפריט ראשי');nav.querySelectorAll('a').forEach(function(a){var u=new URL(a.href);if(u.pathname===location.pathname||(u.pathname.endsWith('/index.html')&&location.pathname===u.pathname.slice(0,-10)))a.setAttribute('aria-current','page');});}
if(nav&&btn){btn.setAttribute('aria-controls',nav.id);function close(){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-label','פתיחת תפריט');}btn.addEventListener('click',function(){var open=btn.getAttribute('aria-expanded')!=='true';nav.classList.toggle('open',open);btn.setAttribute('aria-expanded',String(open));btn.setAttribute('aria-label',open?'סגירת תפריט':'פתיחת תפריט');});nav.addEventListener('click',function(e){if(e.target.closest('a'))close();});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('open')){close();btn.focus();}});document.addEventListener('click',function(e){if(!e.target.closest('header'))close();});window.matchMedia('(min-width:961px)').addEventListener('change',function(e){if(e.matches)close();});}
})();// East & West: shared header styling and the mobile menu, used on every page.
// Desktop: a deep navy bar with a thin sky-to-orange line. Mobile (under 960px): the links open
// from a menu button instead of disappearing.
(function () {
  var css = [
    'header{background:linear-gradient(90deg,#0B2545,#13315C) !important;border-bottom:0 !important;box-shadow:0 14px 34px -22px rgba(11,37,69,.7) !important;backdrop-filter:none !important;}',
    'header::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:linear-gradient(90deg,#1D9DBC,#F08863,#1D9DBC);}',
    'header .wrap > a:first-child img{background:#fff;border-radius:50%;padding:4px;box-sizing:content-box;height:46px !important;width:auto;box-shadow:0 6px 18px -8px rgba(0,0,0,.5);}',
    'header nav a, header a:not(.btn){color:#F3F7FA !important;}',
    'header nav a:hover{color:#F6A98C !important;}',
    'header .btn-sky{box-shadow:0 10px 24px -10px rgba(29,157,188,.9);}',
    '.menu-toggle{display:none;position:absolute;inset-inline-end:18px;top:50%;transform:translateY(-50%);width:46px;height:46px;border-radius:14px;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);cursor:pointer;padding:0;}',
    '.menu-toggle span{display:block;width:20px;height:2px;margin:4px auto;background:#fff;border-radius:2px;transition:transform .25s,opacity .25s;}',
    'header.open .menu-toggle span:nth-child(1){transform:translateY(6px) rotate(45deg);}',
    'header.open .menu-toggle span:nth-child(2){opacity:0;}',
    'header.open .menu-toggle span:nth-child(3){transform:translateY(-6px) rotate(-45deg);}',
    '@media (max-width:960px){',
    '  header .wrap{padding-inline-end:76px;}',
    '  header .wrap > .btn{display:none !important;}',
    '  .menu-toggle{display:block;}',
    '  header nav{display:none !important;}',
    '  header.open nav{display:flex !important;flex-direction:column;position:absolute;top:100%;left:0;right:0;background:#0B2545;padding:10px 22px 22px;gap:4px;border-top:1px solid rgba(255,255,255,.1);box-shadow:0 22px 40px -20px rgba(0,0,0,.6);}',
    '  header.open nav a{margin:0 !important;padding:14px 4px;font-size:17px !important;border-bottom:1px solid rgba(255,255,255,.08);}',
    '}'
  ].join('\n');

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  document.querySelectorAll('header').forEach(function (h) {
    var btn = h.querySelector('.menu-toggle');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var open = h.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    h.querySelectorAll('nav a').forEach(function (a) {
      a.addEventListener('click', function () {
        h.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
      });
    });
  });
})();
