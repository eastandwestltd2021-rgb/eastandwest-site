/* Home: the deck and its map, the sentence that draws a route, the windows, and the globe on demand */
(() => {
const ROOT = document.currentScript && document.currentScript.src ? new URL('..', document.currentScript.src).href : ''; const { $, $$, calm } = EW, d = document, clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/* deck */
const rail = $('.rail');
if (rail) {
  const cards = $$('.card', rail), keys = cards.map(c => c.dataset.k), svg = $('.deck-map svg'), prev = $('[data-prev]'), next = $('[data-next]');
  const map = svg ? new ThMap(svg, { calm, click: k => go(keys.indexOf(k)) }) : { put() {}, on() {}, to() {} }; map.put([210, 440, 470]);
  const CAM = { 'chiang-mai': [214, 330, 450], bangkok: [205, 450, 330], pattaya: [195, 460, 260], 'hua-hin': [170, 480, 260], 'koh-phangan': [150, 610, 170], 'koh-samui': [150, 618, 170], 'khao-lak': [92, 660, 130], phuket: [90, 682, 120], krabi: [98, 686, 110], 'phi-phi': [96, 694, 104] };
  let at = -1, tick = 0;
  const go = i => { const c = cards[clamp(i, 0, cards.length - 1)]; rail.scrollTo({ left: rail.scrollLeft + (c.getBoundingClientRect().right - rail.getBoundingClientRect().right) + (innerWidth < 761 ? parseFloat(getComputedStyle(rail).paddingInlineStart) || 0 : 0), behavior: calm ? 'auto' : 'smooth' }); };
  const sync = () => { tick = 0; const R = rail.getBoundingClientRect(); let best = 0, bd = 1e9;
    cards.forEach((c, i) => { const r = c.getBoundingClientRect(), off = Math.abs(r.right - R.right); if (off < bd) { bd = off; best = i; }
      if (r.right > -80 && r.left < innerWidth + 80 && !calm) { const t = clamp((r.left + r.width / 2 - (R.left + R.width / 2)) / R.width, -1.2, 1.2), W = r.width, q = c._l || (c._l = [$('.cv-sky', c), $('.cv-name', c), $('.cv-land', c)]); q[0].style.transform = `translate3d(${-t * W * .05}px,0,0) scale(1.1)`; q[1].style.transform = `translate3d(${-t * W * .10}px,0,0)`; q[2].style.transform = `translate3d(${t * W * .015}px,0,0) scale(1.03)`; } });
    const end = Math.abs(rail.scrollLeft) >= rail.scrollWidth - rail.clientWidth - 4; if (end) best = cards.length - 1;
    if (best !== at) { at = best; map.on(keys[at]); if (seen) map.to(CAM[keys[at]], 1100); } if (prev) { prev.disabled = Math.abs(rail.scrollLeft) < 6; next.disabled = end; } };
  let seen = false; new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { seen = true; o.disconnect(); map.to(CAM[keys[Math.max(0, at)]], 2000); } }, { threshold: .35 }).observe(rail);
  rail.addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(sync); }, { passive: true }); addEventListener('resize', sync); sync();
  if (prev) { prev.addEventListener('click', () => go(at - 1)); next.addEventListener('click', () => go(at + 1)); }
  rail.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') { e.preventDefault(); go(at + 1); } if (e.key === 'ArrowRight') { e.preventDefault(); go(at - 1); } });
  let down = 0, sx = 0, sl = 0, mv = 0; rail.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button) return; down = 1; mv = 0; sx = e.clientX; sl = rail.scrollLeft; });
  addEventListener('pointermove', e => { if (!down) return; const x = e.clientX - sx; if (!mv && Math.abs(x) > 6) { mv = 1; rail.classList.add('drag'); } if (mv) rail.scrollLeft = sl - x; });
  addEventListener('pointerup', () => { if (!down) return; down = 0; if (mv) { rail.classList.remove('drag'); go(at); } }); rail.addEventListener('click', e => { if (mv) { e.preventDefault(); mv = 0; } }, true); rail.addEventListener('dragstart', e => e.preventDefault());
}

/* composer */
const comp = $('.comp');
if (comp) {
  const MON = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר'];
  const WEST = [2, 2, 2, 2, 1, 0, 0, 0, 0, 1, 2, 2], GULF = [2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 0, 0], SMOKE = m => m === 2 || m === 3;
  const map = new ThMap($('.comp-map svg'), { calm, around: true }); const f = $('.say'), legs = $('.legs'), why = $('.why'), send = $('[data-send]');
  const plan = ({ who, month: m, nights: n, want }) => {
    const west = WEST[m] >= 2 && !(want === 'mix' && GULF[m] >= 2 && WEST[m] >= 2), trans = WEST[m] < 2 && GULF[m] < 2, fam = who === 'משפחה עם ילדים'; let s;
    if (trans) s = { beach: [['bangkok', 1, 2], ['hua-hin', 1.6, 3], ['koh-samui', 2, 3]], kids: [['bangkok', 1, 2], ['hua-hin', 3, 4]], nature: [['bangkok', 1, 2], ['chiang-mai', 2, 3], ['hua-hin', 1.4, 3]], party: [['bangkok', 1.4, 3], ['pattaya', 1.6, 3], ['koh-samui', 1.4, 3]], mix: [['bangkok', 1, 2], ['chiang-mai', 1.4, 3], ['hua-hin', 1.6, 3]] }[want];
    else if (west) s = { beach: [['bangkok', .8, 2], ['krabi', 2, 3], ['phi-phi', .7, 1], ['khao-lak', 2.2, 3]], kids: [['bangkok', .8, 2], ['phuket', 2.4, 4], ['khao-lak', 2, 3]], nature: SMOKE(m) ? [['bangkok', .8, 2], ['krabi', 2, 3], ['khao-lak', 2.4, 4]] : [['bangkok', .8, 2], ['chiang-mai', 1.8, 3], ['khao-lak', 2, 4]], party: [['bangkok', 1.3, 3], ['phuket', 2.2, 4], ['phi-phi', 1, 2]], mix: [['bangkok', .9, 2], ['chiang-mai', 1.4, 3], ['krabi', 1.6, 3], ['phuket', 1.6, 3]] }[want];
    else s = { beach: [['bangkok', .8, 2], ['koh-samui', 2.4, 4], ['koh-phangan', 1.8, 3]], kids: [['hua-hin', 1.2, 3], ['bangkok', .8, 2], ['koh-samui', 2.6, 4]], nature: SMOKE(m) ? [['bangkok', .8, 2], ['koh-samui', 2, 3], ['koh-phangan', 1.8, 3]] : [['bangkok', .8, 2], ['chiang-mai', 1.8, 3], ['koh-samui', 2.2, 4]], party: [['bangkok', 1.3, 3], ['koh-samui', 1.8, 3], ['koh-phangan', 1.4, 3]], mix: SMOKE(m) ? [['bangkok', .9, 2], ['koh-samui', 2, 4], ['koh-phangan', 1.4, 3]] : [['bangkok', .9, 2], ['chiang-mai', 1.4, 3], ['koh-samui', 2, 4]] }[want];
    s = s.map(([k, w, min]) => ({ k, w, min })); const cap = fam ? (n < 10 ? 2 : 3) : n < 8 ? 2 : n < 11 ? 3 : 4; const rank = s.slice().sort((a, b) => (b.k === 'bangkok') - (a.k === 'bangkok') || b.w - a.w);
    let keep = rank.slice(0, cap); while (keep.length > 1 && keep.reduce((t, x) => t + x.min, 0) > n) keep.pop(); s = s.filter(x => keep.includes(x)); let left = n - s.reduce((t, x) => t + x.min, 0); s.forEach(x => x.n = x.min);
    while (left > 0) { const x = s.reduce((a, b) => b.w / (b.n + .5) > a.w / (a.n + .5) ? b : a); x.n++; left--; } if (left < 0) s[0].n += left;
    const M = MON[m]; let t = trans ? `${M} הוא חודש מעבר, עם יותר גשם ברוב האזורים. את האי נסגור איתכם לפי התאריך המדויק.` : west ? `ב${M} הים בחוף המערבי רגוע, ולכן המסלול יורד אליו.` : WEST[m] >= 2 ? `ב${M} נעים בשני החופים. בחרנו במפרץ, כי קל לשלב אותו עם הצפון.` : `ב${M} יש מונסון בחוף המערבי, ולכן המסלול הולך למפרץ, שם נוח יותר.`;
    if (SMOKE(m) && (want === 'nature' || want === 'mix')) t += ' בצפון יש עשן בתקופה הזו, ולכן ויתרנו עליו.'; if (fam) t += ' עם ילדים שמרנו על מעט מעברים.'; return { s, t };
  };
  const width = s => { if (CSS.supports('field-sizing', 'content')) return; const p = d.createElement('span'); p.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font:inherit'; p.textContent = s.options[s.selectedIndex].text; s.parentNode.appendChild(p); s.style.width = p.offsetWidth + 10 + 'px'; p.remove(); };
  const run = () => { $$('select', f).forEach(width); const v = Object.fromEntries(new FormData(f)), q = { who: v.who, month: +v.month, nights: +v.nights, want: v.want }, { s, t } = plan(q), nt = n => n === 1 ? 'לילה אחד' : n + ' לילות';
    legs.innerHTML = s.map((x, i) => `<li style="--i:${i}"><i>${x.n}</i><b><a href="${ROOT}destinations/${x.k}.html">${THN[x.k]}</a></b><span>${x.n === 1 ? 'לילה' : 'לילות'}</span></li>`).join(''); why.textContent = t;
    const big = innerWidth > 900; map.o.dx = big ? .235 : 0; map.fit(s.map(x => x.k), big ? 1.42 : 1.5, big ? 330 : 150); map.route(s);
    const W = f.want.options[f.want.selectedIndex].text; send.href = EW.WA + '?text=' + encodeURIComponent(`היי, אשמח להצעה לטיול בתאילנד.\nמי נוסע: ${v.who}\nמתי: ${MON[q.month]}\nכמה זמן: ${nt(q.nights)}\nמה מחפשים: ${W}\nהמסלול שיצא באתר: ${s.map(x => THN[x.k] + ' ' + nt(x.n)).join(', ')}`); };
  f.addEventListener('change', run); f.addEventListener('submit', e => e.preventDefault()); const now = new Date(); f.month.value = String((now.getMonth() + 2) % 12);
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); run(); } }, { rootMargin: '0px 0px -25% 0px' }).observe(comp); $$('select', f).forEach(width); document.fonts && document.fonts.ready.then(() => $$('select', f).forEach(width));
}

/* window shades go up when the row comes into view */
$$('.win-r').forEach(r => { if (calm || !('IntersectionObserver' in window)) { r.classList.add('open'); return; } new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { r.classList.add('open'); o.disconnect(); } }, { threshold: .3 }).observe(r); });

/* pictures that follow the list */
$$('[data-follow]').forEach(b => { const im = $$('img', b), a = $$('a', b); a.forEach((x, i) => { const f = () => im.forEach((p, j) => p.classList.toggle('on', i === j)); x.addEventListener('pointerenter', f); x.addEventListener('focus', f); }); });

/* globe: loaded only when someone gets near it */
const gl = $('[data-globe]'); if (gl) new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); const s = d.createElement('script'); s.src = gl.dataset.globe; d.body.appendChild(s); } }, { rootMargin: '900px' }).observe(gl);
})();
