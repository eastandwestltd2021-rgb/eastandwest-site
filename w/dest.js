/* Destination pages: small route map, the current month, and the picked attractions */
(() => {
const { $, $$, calm, WA } = EW;
$$('[data-map]').forEach(s => { const ps = s.dataset.map.split(';').map(x => x.split('>')), ks = [...new Set(ps.flat())], m = new ThMap(s, { calm, around: true, only: ks, dash: true }); m.put([215, 440, 640]); m.lines(ps); ks.forEach(k => m.dots[k].g.classList.add('stop')); m.on(s.dataset.on); new IntersectionObserver((e, o) => { if (!e[0].isIntersecting) return; o.disconnect(); m.fit(ks, 1.7, 130, 2400); }, { threshold: .3 }).observe(s); });
$$('.yr-c').forEach(l => { const li = l.children[new Date().getMonth()]; if (li) li.classList.add('now'); });
const pk = $('.pk'); if (pk) {
  const bar = $('.bar'), n = $('b', bar), a = $('a', bar), bx = $$('.pk-l input', pk), name = pk.dataset.name, key = 'ewPick:' + location.pathname; let sv = []; try { sv = JSON.parse(localStorage[key] || '[]'); } catch (e) {} if (!Array.isArray(sv)) sv = [];
  bx.forEach(b => { b.checked = sv.includes(b.value); });
  const run = () => { const v = bx.filter(b => b.checked).map(b => b.value); bar.classList.toggle('on', v.length > 0); bar.inert = !v.length; n.textContent = v.length === 1 ? 'סימנתם מקום אחד' : `סימנתם ${v.length} מקומות`; a.href = WA + '?text=' + encodeURIComponent(`היי, אשמח להצעה ל${name}.\nמה שאהבתי באתר:\n` + v.map(x => '• ' + x).join('\n')); try { localStorage[key] = JSON.stringify(v); } catch (e) {} };
  bx.forEach(b => b.addEventListener('change', run)); run();
  const fb = $$('.pk-f button', pk); fb.forEach(b => b.addEventListener('click', () => { fb.forEach(x => x.setAttribute('aria-pressed', String(x === b))); $$('.pk-l li', pk).forEach(l => { l.hidden = b.dataset.c && l.dataset.c !== b.dataset.c; }); }));
}
})();
