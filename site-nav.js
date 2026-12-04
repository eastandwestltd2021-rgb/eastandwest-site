// Shared East & West navigation and editorial design system.
(function(){
'use strict';
var script=document.currentScript;var root=new URL('.',script.src);
var theme=document.createElement('link');theme.rel='stylesheet';theme.href=new URL('premium.css',root).href;theme.id='ew-premium-theme';document.head.appendChild(theme);
var main=document.querySelector('main');if(main){if(!main.id)main.id='main-content';var skip=document.createElement('a');skip.className='ew-skip';skip.href='#'+main.id;skip.textContent='דילוג לתוכן';document.body.insertBefore(skip,document.body.firstChild);}

document.querySelectorAll('a[href]').forEach(function(a){if(new URL(a.href).pathname.endsWith('/how.html'))a.remove();});
var nav=document.querySelector('header nav');var btn=document.querySelector('.menu-toggle');
if(nav){nav.id='ew-main-nav';nav.setAttribute('aria-label','תפריט ראשי');nav.querySelectorAll('a').forEach(function(a){var u=new URL(a.href);if(u.pathname===location.pathname||(u.pathname.endsWith('/index.html')&&location.pathname===u.pathname.slice(0,-10)))a.setAttribute('aria-current','page');});}
if(nav&&btn){btn.setAttribute('aria-controls',nav.id);function close(){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-label','פתיחת תפריט');}btn.addEventListener('click',function(){var open=btn.getAttribute('aria-expanded')!=='true';nav.classList.toggle('open',open);btn.setAttribute('aria-expanded',String(open));btn.setAttribute('aria-label',open?'סגירת תפריט':'פתיחת תפריט');});nav.addEventListener('click',function(e){if(e.target.closest('a'))close();});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('open')){close();btn.focus();}});document.addEventListener('click',function(e){if(!e.target.closest('header'))close();});window.matchMedia('(min-width:961px)').addEventListener('change',function(e){if(e.matches)close();});}
})();
