/* East & West: social icons in the header. Glossy 3D brand buttons.
   Desktop: at the end of the header row. Mobile: pinned right after the logo, one line, no overlap.
   Facebook, Instagram, TikTok, WhatsApp. Each link has an aria-label. */
(function () {
  if (document.querySelector('.sb-inline')) return;

  var css = [
    '.sb-inline{display:flex;align-items:center;gap:12px;flex:0 0 auto;position:relative;z-index:3;}',
    '.sb-inline a{position:relative!important;left:auto!important;right:auto!important;top:auto!important;margin:0!important;flex:0 0 42px;width:42px!important;height:42px!important;min-height:0!important;padding:0!important;border-radius:50%;display:inline-flex!important;align-items:center;justify-content:center;text-decoration:none;color:#fff;overflow:hidden;isolation:isolate;transition:transform .18s ease,filter .18s ease;}',
    '.sb-inline a::before{content:"";position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 32% 24%,rgba(255,255,255,.7) 0%,rgba(255,255,255,.12) 38%,rgba(0,0,0,0) 60%),radial-gradient(circle at 70% 110%,rgba(0,0,0,.35),rgba(0,0,0,0) 55%);z-index:-1;}',
    '.sb-inline a::after{content:"";position:absolute;left:14%;right:14%;top:6%;height:38%;border-radius:50%;background:linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,0));z-index:-1;}',
    '.sb-inline a:hover{transform:translateY(-3px) scale(1.04);filter:brightness(1.08);}',
    '.sb-inline svg{display:block;width:22px!important;height:22px!important;fill:#fff;filter:drop-shadow(0 2px 2px rgba(0,0,0,.45));flex:0 0 22px;}',
    '.sb-inline .sb-fb{background:linear-gradient(160deg,#4C9BFF 0%,#1877F2 45%,#0B4FC4 100%);box-shadow:inset 0 -4px 7px rgba(0,20,80,.45),inset 0 2px 3px rgba(255,255,255,.35),0 10px 16px -6px rgba(0,0,0,.75),0 0 0 2px rgba(255,255,255,.12);}',
    '.sb-inline .sb-ig{background:linear-gradient(150deg,#FEDA77 0%,#F58529 25%,#DD2A7B 55%,#8134AF 80%,#515BD4 100%);box-shadow:inset 0 -4px 7px rgba(80,0,60,.4),inset 0 2px 3px rgba(255,255,255,.35),0 10px 16px -6px rgba(0,0,0,.75),0 0 0 2px rgba(255,255,255,.12);}',
    '.sb-inline .sb-tt{background:linear-gradient(160deg,#3A3A3A 0%,#111 45%,#000 100%);box-shadow:inset 0 -4px 7px rgba(0,0,0,.7),inset 0 2px 3px rgba(255,255,255,.22),0 10px 16px -6px rgba(0,0,0,.8),0 0 0 2px rgba(37,244,238,.35),3px 3px 0 0 rgba(254,44,85,.35);}',
    '.sb-inline .sb-wa{background:linear-gradient(160deg,#5CEB8A 0%,#25D366 45%,#128C4A 100%);box-shadow:inset 0 -4px 7px rgba(0,60,20,.4),inset 0 2px 3px rgba(255,255,255,.4),0 10px 16px -6px rgba(0,0,0,.75),0 0 0 2px rgba(255,255,255,.12);}',
    '@media (max-width:1100px){.sb-inline{gap:9px;}.sb-inline a{flex-basis:36px;width:36px!important;height:36px!important;}.sb-inline svg{width:18px!important;height:18px!important;flex-basis:18px;}}',
    '@media (max-width:900px){header .wrap{justify-content:flex-start!important;gap:12px!important;}header .wrap>.sb-inline{order:1;}.sb-inline{gap:8px;}.sb-inline a{flex-basis:34px;width:34px!important;height:34px!important;}.sb-inline svg{width:16px!important;height:16px!important;flex-basis:16px;}}'
  ].join('');

  var I = {
    fb: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.2c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22z"/></svg>',
    ig: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 7.2a4.8 4.8 0 1 0 0 9.6 4.8 4.8 0 0 0 0-9.6zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2zM17.3 6.5a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM21.8 7.3c-.1-1.5-.5-2.9-1.6-4-1.1-1.1-2.5-1.5-4-1.6C15.1 1.6 8.9 1.6 7.4 1.7 5.9 1.8 4.5 2.2 3.4 3.3 2.3 4.4 1.9 5.8 1.8 7.3c-.1 1.5-.1 7.7 0 9.2.1 1.5.5 2.9 1.6 4 1.1 1.1 2.5 1.5 4 1.6 1.5.1 7.7.1 9.2 0 1.5-.1 2.9-.5 4-1.6 1.1-1.1 1.5-2.5 1.6-4 .1-1.5.1-7.7 0-9.2z"/></svg>',
    tt: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.1a6.3 6.3 0 1 0 5.4 6.2V8.8a7.6 7.6 0 0 0 4.4 1.4V6.8a4.4 4.4 0 0 1-4.4-4.8z"/></svg>',
    wa: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.2.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3a2.5 2.5 0 0 0-.8 1.9 4.3 4.3 0 0 0 .9 2.3 9.9 9.9 0 0 0 3.8 3.4c1.4.6 2 .7 2.7.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3z"/></svg>'
  };

  var group = document.createElement('div');
  group.className = 'sb-inline';
  group.innerHTML =
    '<a class="sb-fb" href="https://www.facebook.com/profile.php?id=61570224022534" target="_blank" rel="noopener" aria-label="פייסבוק">' + I.fb + '</a>' +
    '<a class="sb-ig" href="https://www.instagram.com/eastandwest2021/" target="_blank" rel="noopener" aria-label="אינסטגרם">' + I.ig + '</a>' +
    '<a class="sb-tt" href="https://www.tiktok.com/@eastandwestltd" target="_blank" rel="noopener" aria-label="טיקטוק">' + I.tt + '</a>' +
    '<a class="sb-wa" href="https://wa.me/972555635730" target="_blank" rel="noopener" aria-label="וואטסאפ">' + I.wa + '</a>';

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var wrap = document.querySelector('header .wrap');
  if (!wrap) return;
  wrap.appendChild(group);
  // On small screens, move the icons right after the logo so they sit beside it.
  var logo = wrap.querySelector('a');
  var mq = window.matchMedia('(max-width:900px)');
  function place() {
    if (mq.matches && logo) logo.insertAdjacentElement('afterend', group);
    else wrap.appendChild(group);
  }
  place();
  if (mq.addEventListener) mq.addEventListener('change', place);
})();
