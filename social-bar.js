/* East & West: social icons in the header. Flat accessible brand buttons.
   Desktop: at the end of the header row. Mobile: pinned right after the logo, one line, no overlap.
   Facebook, Instagram, TikTok, WhatsApp. Each link has an aria-label. */
(function () {
  if (document.querySelector('.sb-inline')) return;

  var css = ".sb-inline{display:flex;align-items:center;gap:8px;flex:0 0 auto;position:relative;z-index:3}.sb-inline a{position:relative!important;left:auto!important;right:auto!important;top:auto!important;margin:0!important;flex:0 0 40px;width:40px!important;height:40px!important;min-height:40px!important;padding:0!important;border-radius:50%;display:inline-flex!important;align-items:center;justify-content:center;text-decoration:none;color:#fff!important;background:transparent!important;border:1px solid #ffffff45;box-shadow:none!important;transition:background .18s,border-color .18s}.sb-inline a::before,.sb-inline a::after{display:none!important}.sb-inline a:hover{background:#ffffff16!important;border-color:#e5d0b0;transform:none!important;filter:none!important}.sb-inline a:focus-visible{outline:2px solid #e5d0b0;outline-offset:3px}.sb-inline svg{display:block;width:20px!important;height:20px!important;fill:currentColor;filter:none!important;flex:0 0 20px}@media(max-width:900px){header .wrap{justify-content:flex-start!important;gap:12px!important}header .wrap>.sb-inline{order:1}.sb-inline{gap:6px}}";

  var I = {
    fb: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.2c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22z"/></svg>',
    ig: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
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
