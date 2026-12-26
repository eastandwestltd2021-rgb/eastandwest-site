/* Guides and service pages: month map, routes on maps, two islands, the price sun, filters and snow */
(() => {
const { $, $$, calm, WA } = EW, d = document, MON = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר'];
const pick = (bs, i) => bs.forEach((b, j) => b.setAttribute('aria-pressed', String(i === j))), now = new Date().getMonth(), near = (e, f, m = '200px') => new IntersectionObserver((x, o) => { if (x[0].isIntersecting) { o.disconnect(); f(); } }, { rootMargin: m }).observe(e);

/* thailand by month */
const mh = $('.mh'); if (mh) {
  const D = JSON.parse($('#mh-d').textContent), bs = $$('.mo button', mh), out = $('.mo-r', mh), svg = $('.mh-map svg'), map = new ThMap(svg, { calm, around: true });
  const cam = ms => { const big = innerWidth > 900; map.o.dx = big ? .22 : .02; const w = svg.clientWidth, h = svg.clientHeight, a = TH.pos['chiang-mai'][1], z = TH.pos['phi-phi'][1], t = big ? .19 : .27, b = big ? .93 : .92, H = (z - a) / (b - t), W = H * w / h; map.to([TH.pos.bangkok[0] + (big ? .21 * W : .02 * W), a - t * H + H / 2, W], ms); };
  const run = i => { pick(bs, i); for (const k in D.m) { const g = map.dots[k].g; g.classList.remove('g0', 'g1', 'g2'); g.classList.add('g' + D.m[k][i]); }
    const top = Object.keys(D.m).filter(k => D.m[k][i] === 2), best = top.length ? top : Object.keys(D.m).filter(k => D.m[k][i] === 1); out.innerHTML = `<h2>${top.length ? 'הכי נעים' : 'חודש מעבר, אבל אפשר'} ב${MON[i]}</h2><div class="mo-n">${best.map(k => `<a href="destinations/${k}.html">${THN[k]}</a>`).join('')}</div><p>${D.t[i]}</p>`; };
  bs.forEach((b, i) => b.addEventListener('click', () => run(i))); map.put([215, 440, 900]); cam(2200); run(now); addEventListener('resize', () => cam(0));
}

/* small maps: a drawn route, or the places that are in season */
$$('[data-route]').forEach(s => { const L = s.dataset.route.split(',').map(x => { const [k, n] = x.split(':'); return { k, n }; }), m = new ThMap(s, { calm, around: true, only: [...new Set(L.map(x => x.k))] }); m.put([215, 440, 640]); near(s, () => { m.fit(L.map(x => x.k), 1.45, 150, 1800); m.route(L); }, '-60px'); });
$$('[data-lit]').forEach(s => { const L = s.dataset.lit.split(','), m = new ThMap(s, { calm, around: true, gap: 21 }); m.put([215, 440, 640]); L.forEach(k => m.dots[k].g.classList.add('g2')); near(s, () => m.fit(['chiang-mai', 'phi-phi'], 1.12, 300, 1600), '-60px'); });

/* two islands */
const vs = $('.vs'); if (vs) {
  const W = [2, 2, 2, 2, 1, 0, 0, 0, 0, 1, 2, 2], G = [2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 0, 0], bs = $$('.vb .mo button'), S = $$('.vs-s'), p = $('.vb p');
  const run = i => { pick(bs, i); const a = W[i], b = G[i]; S[0].classList.toggle('win', a > b); S[1].classList.toggle('win', b > a); S.forEach(x => x.classList.toggle('dim', a !== b && !x.classList.contains('win')));
    p.innerHTML = a > b ? `<b>ב${MON[i]}, פוקט.</b> העונה היבשה בחוף המערבי, ובמפרץ יורדים הגשמים החזקים של השנה.` : b > a ? `<b>ב${MON[i]}, קו סמוי.</b> במפרץ נוח בדרך כלל, ובפוקט ${i === 4 ? 'מתחילה עונת המונסון' : 'זו עונת המונסון'}.` : a === 2 ? `<b>ב${MON[i]} נעים בשניהם.</b> כאן מחליטה האווירה: פוקט למגוון ולבילויים, קו סמוי לשקט ולמרחקים קצרים.` : `<b>${MON[i]} הוא חודש מעבר בשניהם,</b> עם יותר גשם. כתבו לנו את התאריך המדויק ונבדוק.`; };
  bs.forEach((b, i) => b.addEventListener('click', () => run(i))); run((now + 1) % 12); setTimeout(() => dispatchEvent(new Event('resize')), 1300);
}

/* the price sun: every choice moves it up or down */
const pr = $('.pr-f'); if (pr) {
  const sun = $('.pr-sun'), t = $('.pr-t'), a = $('.gb, .go', pr), T = [[2, 'הגרסה החסכונית'], [4, 'באמצע הדרך'], [6, 'חופשה מפנקת'], [9, 'הגרסה היוקרתית']];
  const run = () => { const c = $$('input:checked', pr), s = c.reduce((x, i) => x + +i.dataset.v, 0), h = sun.parentNode.clientHeight, y = (h - 150) * (1 - s / 8) * .78; sun.style.setProperty('--sy', y.toFixed(0) + 'px'); t.textContent = T.find(x => s <= x[0])[1]; a.href = WA + '?text=' + encodeURIComponent('היי, אשמח להצעת מחיר לתאילנד.\n' + c.map(i => i.dataset.l + ': ' + i.value).join('\n')); };
  pr.addEventListener('change', run); addEventListener('resize', run); run();
}

/* filters */
$$('[data-filter]').forEach(f => { const bs = $$('button', f), L = $$(f.dataset.filter + ' > li'), st = $('.sk-n'); bs.forEach(b => b.addEventListener('click', () => { bs.forEach(x => x.setAttribute('aria-pressed', String(x === b))); let n = 0; L.forEach(l => { l.hidden = !!b.dataset.k && !l.dataset.k.split(' ').includes(b.dataset.k); if (!l.hidden) n++; }); if (st) st.textContent = n + ' אתרים'; })); });

/* months row: mark the current one */
$$('.yr-c').forEach(l => { const li = l.children[now]; if (li && l.children.length === 12) li.classList.add('now'); });

/* the window shade */
const bw = $('.bw'); if (bw) { calm ? bw.classList.add('open') : setTimeout(() => bw.classList.add('open'), 350); const im = $$('.pane img', bw); let i = 0, busy = false; $$('.bw-l a', bw).forEach((a, j) => ['pointerenter', 'focus'].forEach(e => a.addEventListener(e, () => { busy = true; i = j; }))); if (!calm) setInterval(() => { if (busy || !EW.moving || d.hidden) return; i = (i + 1) % im.length; im.forEach((x, j) => x.classList.toggle('on', j === i)); }, 3600); }

/* snow */
const sn = $('.snow'); if (sn && !calm) {
  const x = sn.getContext('2d'); let w, h, on = false, raf = 0, last = 0; const F = Array.from({ length: 150 }, () => ({ x: Math.random(), y: Math.random(), z: Math.random() }));
  const size = () => { const q = Math.min(devicePixelRatio || 1, 1.5); w = sn.width = sn.clientWidth * q; h = sn.height = sn.clientHeight * q; };
  const draw = t => { raf = 0; if (!on) return; raf = requestAnimationFrame(draw); if (!EW.moving) return; const dt = Math.min(50, t - last || 16); last = t; x.clearRect(0, 0, w, h); x.fillStyle = '#fff'; for (const f of F) { const s = .25 + f.z * f.z; f.y += dt * .000045 * (1 + s * 1.9); f.x += Math.sin(t / 2400 + f.z * 40) * .00022 + dt * .000006; if (f.y > 1.03) { f.y = -.03; f.x = Math.random(); } if (f.x > 1.02) f.x = -.02; x.globalAlpha = .35 + .6 * f.z; x.beginPath(); x.arc(f.x * w, f.y * h, w / 1440 * (1 + s * 3.3) + .5, 0, 7); x.fill(); } };
  size(); new ResizeObserver(size).observe(sn); new IntersectionObserver(e => { on = e[0].isIntersecting; if (on && !raf) raf = requestAnimationFrame(draw); }).observe(sn);
}
})();
