/* East & West: social and contact icons placed in the header row, beside the quote button.
   Brand-coloured round icons, one uniform size, one line. Visible on desktop and mobile.
   Each link has an aria-label. Facebook, Instagram, TikTok, WhatsApp, phone and email. */
(function () {
  if (document.querySelector('.sb-inline')) return;

  var css = [
    '.sb-inline{display:flex;align-items:center;gap:10px;flex-wrap:nowrap;flex:0 0 auto;}',
    '.sb-inline a{width:40px!important;height:40px!important;border-radius:50%;display:inline-flex!important;align-items:center;justify-content:center;text-decoration:none;flex:0 0 40px;transition:transform .2s,box-shadow .2s;box-shadow:0 6px 16px -8px rgba(0,0,0,.6);padding:0!important;min-height:0!important;}',
    '.sb-inline a:hover{transform:translateY(-2px);box-shadow:0 10px 22px -8px rgba(0,0,0,.7);}',
    '.sb-inline svg{display:block;width:22px!important;height:22px!important;fill:#fff;flex:0 0 22px;}',
    '.sb-inline .sb-fb{background:#1877F2!important;}',
    '.sb-inline .sb-ig{background:linear-gradient(135deg,#F58529,#DD2A7B 50%,#8134AF)!important;}',
    '.sb-inline .sb-tt{background:#010101!important;}',
    '.sb-inline .sb-wa{background:#25D366!important;}',
    '.sb-inline .sb-ph{background:#087E8B!important;}',
    '.sb-inline .sb-ml{background:#FFC19B!important;}',
    '.sb-inline .sb-ml svg{fill:#071E35;}',
    '@media (max-width:1100px){.sb-inline{gap:6px;}.sb-inline a{width:34px!important;height:34px!important;flex-basis:34px;}.sb-inline svg{width:18px!important;height:18px!important;flex-basis:18px;}}',
    '@media (max-width:760px){.sb-inline .sb-ml{display:none;}}'
  ].join('');

  var I = {
    fb: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.2c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22z"/></svg>',
    ig: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 7.2a4.8 4.8 0 1 0 0 9.6 4.8 4.8 0 0 0 0-9.6zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2zM17.3 6.5a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM21.8 7.3c-.1-1.5-.5-2.9-1.6-4-1.1-1.1-2.5-1.5-4-1.6C15.1 1.6 8.9 1.6 7.4 1.7 5.9 1.8 4.5 2.2 3.4 3.3 2.3 4.4 1.9 5.8 1.8 7.3c-.1 1.5-.1 7.7 0 9.2.1 1.5.5 2.9 1.6 4 1.1 1.1 2.5 1.5 4 1.6 1.5.1 7.7.1 9.2 0 1.5-.1 2.9-.5 4-1.6 1.1-1.1 1.5-2.5 1.6-4 .1-1.5.1-7.7 0-9.2z"/></svg>',
    tt: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.1a6.3 6.3 0 1 0 5.4 6.2V8.8a7.6 7.6 0 0 0 4.4 1.4V6.8a4.4 4.4 0 0 1-4.4-4.8z"/></svg>',
    wa: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.2.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3a2.5 2.5 0 0 0-.8 1.9 4.3 4.3 0 0 0 .9 2.3 9.9 9.9 0 0 0 3.8 3.4c1.4.6 2 .7 2.7.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3z"/></svg>',
    ph: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
    ml: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L20 8V7l-8 5-8-5v1z"/></svg>'
  };

  var group = document.createElement('div');
  group.className = 'sb-inline';
  group.innerHTML =
    '<a class="sb-fb" href="https://www.facebook.com/profile.php?id=61570224022534" target="_blank" rel="noopener" aria-label="פייסבוק">' + I.fb + '</a>' +
    '<a class="sb-ig" href="https://www.instagram.com/eastandwest2021/" target="_blank" rel="noopener" aria-label="אינסטגרם">' + I.ig + '</a>' +
    '<a class="sb-tt" href="https://www.tiktok.com/@eastandwestltd" target="_blank" rel="noopener" aria-label="טיקטוק">' + I.tt + '</a>' +
    '<a class="sb-wa" href="https://wa.me/972555635730" target="_blank" rel="noopener" aria-label="וואטסאפ">' + I.wa + '</a>' +
    '<a class="sb-ph" href="tel:+972555635730" aria-label="התקשרו 055-563-5730">' + I.ph + '</a>' +
    '<a class="sb-ml" href="mailto:eastandwestltd2021@gmail.com" aria-label="שליחת מייל">' + I.ml + '</a>';

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var wrap = document.querySelector('header .wrap');
  if (wrap) wrap.appendChild(group);
})();
