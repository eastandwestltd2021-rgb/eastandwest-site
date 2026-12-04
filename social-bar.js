/* East & West: top contact and social bar, shown above the header on every page.
   Links: Facebook, Instagram, TikTok, WhatsApp, phone and email. Decorative icons are aria-hidden;
   each link has a visible label or an aria-label. */
(function () {
  if (document.querySelector('.social-bar')) return;

  var css = [
    '.social-bar{background:#06192b;color:#fff;font-family:Heebo,Arial,sans-serif;border-bottom:1px solid #ffffff1f;position:relative;z-index:60;}',
    '.social-bar .sb-wrap{max-width:1180px;margin:0 auto;padding:10px 24px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;}',
    '.social-bar .sb-links{display:flex;align-items:center;gap:10px;flex-wrap:wrap;}',
    '.social-bar a{display:inline-flex;align-items:center;justify-content:center;gap:8px;color:#fff;text-decoration:none;font-size:14px;font-weight:700;border-radius:999px;transition:transform .2s,background .2s;}',
    '.social-bar a:hover{transform:translateY(-2px);}',
    '.social-bar .sb-icon{width:38px;height:38px;border:1px solid #ffffff33;background:#ffffff14;}',
    '.social-bar .sb-icon:hover{background:#7ee3df;color:#06192b;border-color:#7ee3df;}',
    '.social-bar .sb-icon svg{width:18px;height:18px;fill:currentColor;}',
    '.social-bar .sb-pill{padding:9px 16px;background:#ffffff14;border:1px solid #ffffff33;}',
    '.social-bar .sb-pill:hover{background:#7ee3df;color:#06192b;border-color:#7ee3df;}',
    '.social-bar .sb-pill svg,.social-bar .sb-wa svg,.social-bar .sb-call svg{width:18px;height:18px;fill:currentColor;}',
    '.social-bar .sb-wa{padding:9px 18px;background:#25D366;color:#06192b;}',
    '.social-bar .sb-wa:hover{background:#3ee07b;}',
    '.social-bar .sb-call{padding:9px 18px;background:#ffc19b;color:#071e35;}',
    '.social-bar .sb-call:hover{background:#ffd6b8;}',
    '.social-bar .sb-text{font-size:14px;color:#c5d6e3;}',
    '@media (max-width:760px){.social-bar .sb-wrap{justify-content:center;padding:10px 12px;}.social-bar .sb-text{display:none;}}'
  ].join('');

  var I = {
    fb: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.2c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22z"/></svg>',
    ig: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 7.2a4.8 4.8 0 1 0 0 9.6 4.8 4.8 0 0 0 0-9.6zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2zM17.3 6.5a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM21.8 7.3c-.1-1.5-.5-2.9-1.6-4-1.1-1.1-2.5-1.5-4-1.6C15.1 1.6 8.9 1.6 7.4 1.7 5.9 1.8 4.5 2.2 3.4 3.3 2.3 4.4 1.9 5.8 1.8 7.3c-.1 1.5-.1 7.7 0 9.2.1 1.5.5 2.9 1.6 4 1.1 1.1 2.5 1.5 4 1.6 1.5.1 7.7.1 9.2 0 1.5-.1 2.9-.5 4-1.6 1.1-1.1 1.5-2.5 1.6-4 .1-1.5.1-7.7 0-9.2z"/></svg>',
    tt: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.1a6.3 6.3 0 1 0 5.4 6.2V8.8a7.6 7.6 0 0 0 4.4 1.4V6.8a4.4 4.4 0 0 1-4.4-4.8z"/></svg>',
    wa: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.2.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3a2.5 2.5 0 0 0-.8 1.9 4.3 4.3 0 0 0 .9 2.3 9.9 9.9 0 0 0 3.8 3.4c1.4.6 2 .7 2.7.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.4-.3z"/></svg>',
    ph: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
    ml: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L20 8V7l-8 5-8-5v1z"/></svg>'
  };

  var html = '<div class="sb-wrap">' +
    '<div class="sb-links">' +
      '<a class="sb-icon" href="https://www.facebook.com/profile.php?id=61570224022534" target="_blank" rel="noopener" aria-label="פייסבוק">' + I.fb + '</a>' +
      '<a class="sb-icon" href="https://www.instagram.com/eastandwest2021/" target="_blank" rel="noopener" aria-label="אינסטגרם">' + I.ig + '</a>' +
      '<a class="sb-icon" href="https://www.tiktok.com/@eastandwestltd" target="_blank" rel="noopener" aria-label="טיקטוק">' + I.tt + '</a>' +
      '<a class="sb-wa" href="https://wa.me/972555635730" target="_blank" rel="noopener">' + I.wa + '<span>וואטסאפ</span></a>' +
    '</div>' +
    '<div class="sb-links">' +
      '<span class="sb-text">שעות פעילות 08:00–18:00</span>' +
      '<a class="sb-pill" href="mailto:eastandwestltd2021@gmail.com">' + I.ml + '<span>מייל</span></a>' +
      '<a class="sb-call" href="tel:+972555635730">' + I.ph + '<span dir="ltr">055-563-5730</span></a>' +
    '</div>' +
  '</div>';

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var bar = document.createElement('div');
  bar.className = 'social-bar';
  bar.setAttribute('role', 'region');
  bar.setAttribute('aria-label', 'קישורים לרשתות ויצירת קשר');
  bar.innerHTML = html;
  document.body.insertBefore(bar, document.body.firstChild);
})();
