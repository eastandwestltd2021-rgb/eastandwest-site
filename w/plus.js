/* The selling parts of the home page and the guide pages: the quote bar, the services, the driver's sign,
   the ready routes, the city guide with its map, and one saved list that follows the visitor through the site. */
(() => {
const d = document, $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const WA = 'https://wa.me/972555635730?text=', wa = t => WA + encodeURIComponent(t);
const base = (d.currentScript && d.currentScript.getAttribute('src') || '').replace(/w\/plus\.js.*$/, '');
const read = (k, v) => { try { return JSON.parse(localStorage[k]) || v; } catch { return v; } }, save = (k, v) => { try { localStorage[k] = JSON.stringify(v); } catch {} };
setTimeout(() => { if (d.getElementById('film') && !window.EWDIR) d.documentElement.classList.remove('has-film'); }, 15000); // only if the film script itself never arrived
const el = (tag, cls, text) => { const e = d.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>';

/* ---------- where, when, who: chosen once, carried into every message ---------- */
const trip = read('ewTrip', {});
const tail = (tag, skip = '') => ['where', 'when', 'who'].filter(k => trip[k] && !skip.includes(k)).map(k => `\n${{ where: 'לאן', when: 'מתי', who: 'מי נוסע' }[k]}: ${trip[k]}`).join('') + (tag ? `\n(מהאתר, ${tag})` : '');
const qq = $('.qq');
if (qq) {
  const when = $('[name=when]', qq), go = $('a', qq), M = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר'], n = new Date(), g = $('optgroup', when);
  g.replaceChildren(...Array.from({ length: 12 }, (_, i) => { const x = new Date(n.getFullYear(), n.getMonth() + i, 1); return new Option(`${M[x.getMonth()]} ${x.getFullYear()}`); }));
  const paint = () => { const f = new FormData(qq); for (const k of ['where', 'when', 'who']) trip[k] = f.get(k) || ''; save('ewTrip', trip); go.href = wa(`היי, ${trip.who === 'אני לבד' ? 'אשמח' : 'נשמח'} להצעה לחופשה בתאילנד.` + tail('המסך הראשון')); refresh(); };
  for (const s of $$('select', qq)) { if (trip[s.name] && [...s.options].some(o => o.value === trip[s.name])) s.value = trip[s.name]; s.addEventListener('change', paint); }
  qq.addEventListener('submit', e => e.preventDefault()); setTimeout(paint);
}
/* links that carry a message: data-wa is the text, data-tag says which part of the page it came from */
const refresh = () => $$('a[data-wa]').forEach(a => { a.href = wa(a.dataset.wa.replace(/\\n/g, '\n') + tail(a.dataset.tag, a.dataset.skip)); });

/* ---------- services ---------- */
const sv = $('.sv');
if (sv) { const go = $('.al-c a'), t = $('.al-c a span'); const f = () => { const on = $$('input:checked', sv).map(i => i.value); go.dataset.wa = on.length ? `היי, נשמח להצעה שכוללת: ${on.join(', ')}.` : 'היי, נשמח להצעה לחופשה בתאילנד, עם הכול מהכול.'; t.textContent = on.length ? `לקבל הצעה עם ${on.length === 1 ? 'השירות שסימנתי' : on.length + ' השירותים שסימנתי'}` : 'לקבל הצעה שכוללת הכול'; refresh(); }; sv.addEventListener('change', f); f(); }

/* ---------- the driver's sign ---------- */
const sg = $('.sg');
if (sg) {
  const b = $('.sg-b', sg), n = $('.sg-p b', sg), i = $('input[type=text]', sg), a = $('a', sg);
  const fit = () => { n.style.fontSize = ''; const w = n.parentElement.clientWidth - 34; let z = Math.min(b.clientHeight * .36, 104); n.style.fontSize = z + 'px'; while (n.scrollWidth > w && z > 20) n.style.fontSize = (z -= 2) + 'px'; };
  const f = () => { const v = i.value.trim().slice(0, 22); n.textContent = v ? (/^(משפחת|זוג|קבוצת|מר|גברת|גב׳|ד״ר)\s/.test(v) || /[a-z]/i.test(v) ? v : 'משפחת ' + v) : 'משפחת ישראלי'; fit(); b.classList.toggle('go', !!v); a.dataset.wa = 'היי, נשמח להצעה לחופשה עם נהג שמחכה לנו בשדה.' + (v ? ` על השלט: ${n.textContent}.` : ''); refresh(); };
  i.addEventListener('input', f); new ResizeObserver(fit).observe(b); d.fonts && d.fonts.ready.then(fit); $('form', sg).addEventListener('submit', e => e.preventDefault()); f();
}

/* ---------- ready routes: native scroll, two arrows ---------- */
const pr = $('.pz-r');
if (pr) { const [p, n] = $$('.pz-n button'), step = () => pr.firstElementChild.offsetWidth + 24; const f = () => { const x = Math.abs(pr.scrollLeft); p.disabled = x < 8; n.disabled = x > pr.scrollWidth - pr.clientWidth - 8; }; p.addEventListener('click', () => pr.scrollBy({ left: step(), behavior: 'smooth' })); n.addEventListener('click', () => pr.scrollBy({ left: -step(), behavior: 'smooth' })); pr.addEventListener('scroll', f, { passive: true }); f(); }

/* ---------- the saved list ---------- */
let list = read('ewList', []); const has = (c, a) => list.some(x => x[0] === c && x[1] === a);
const bar = $('.lb');
const drawList = () => {
  $$('.plus').forEach(b => { const on = has(b.dataset.c, b.dataset.a); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', (on ? 'להסיר מהרשימה: ' : 'להוסיף לרשימה שלי: ') + b.dataset.a); b.closest('li') && b.closest('.ga') && b.closest('li').classList.toggle('in', on); });
  if (!bar) return; bar.hidden = !list.length; $('b', bar).textContent = list.length === 1 ? 'מקום אחד ברשימה' : list.length + ' מקומות ברשימה';
  const by = {}; list.forEach(([c, a]) => (by[c] = by[c] || []).push(a)); $('a', bar).dataset.wa = 'היי, אלה המקומות שסימנו באתר:\n' + Object.entries(by).map(([c, a]) => `${c}: ${a.join(', ')}`).join('\n') + '\nנשמח להצעה לחופשה שכוללת אותם.'; refresh();
};
d.addEventListener('click', e => { const b = e.target.closest('.plus'); if (!b) return; e.preventDefault(); const { c, a } = b.dataset; list = has(c, a) ? list.filter(x => !(x[0] === c && x[1] === a)) : [...list, [c, a]]; save('ewList', list); drawList(); });
bar && $('button', bar).addEventListener('click', () => { list = []; save('ewList', list); drawList(); });

/* ---------- places without a photo get their own map: the way from Bangkok, and who is nearby ---------- */
const svgEl = (t, a, p) => { const e = d.createElementNS('http://www.w3.org/2000/svg', t); for (const k in a) e.setAttribute(k, a[k]); p && p.append(e); return e; };
function spot(m, [x, y], he, near) {
  const B = [172.8, 410.7], far = Math.hypot(B[0] - x, B[1] - y), w = 250, h = 180, tow = Math.min(.22, 28 / (far || 1)), cx = x + (B[0] - x) * tow, cy = y + (B[1] - y) * tow;
  m.setAttribute('viewBox', `${cx - w / 2} ${cy - h / 2} ${w} ${h}`); m.setAttribute('preserveAspectRatio', 'xMidYMid slice'); svgEl('path', { d: TH.T, class: 'land' }, m);
  if (far > 14) { const qx = (B[0] + x) / 2 + (y - B[1]) * .16, qy = (B[1] + y) / 2 - (x - B[0]) * .16; svgEl('path', { d: `M${B[0]} ${B[1]}Q${qx} ${qy} ${x} ${y}`, class: 'way' }, m); }
  const put = [[x, y], [x, y + 25], [x - 24, y + 25], [x + 24, y + 25]]; for (const [n, nx, ny] of [['בנגקוק', ...B], ...near]) { if (put.some(p => Math.hypot(p[0] - nx, (p[1] - ny) * 1.6) < 26) || Math.abs(nx - cx) > w / 2 - 16 || Math.abs(ny - cy) > h / 2 - 10) continue; put.push([nx, ny]); svgEl('circle', { cx: nx, cy: ny, r: 2, class: 'n' }, m); svgEl('text', { x: nx, y: ny - 5, class: 'n', 'text-anchor': 'middle' }, m).textContent = n; }
  svgEl('circle', { cx: x, cy: y, r: 15, class: 'h' }, m); svgEl('circle', { cx: x, cy: y, r: 8.5, class: 'h2' }, m); svgEl('circle', { cx: x, cy: y, r: 4, class: 'c' }, m); svgEl('text', { x, y: y + 31, class: 'me', 'text-anchor': 'middle' }, m).textContent = he;
}

/* ---------- the city guide ---------- */
const gd = $('.cg');
if (gd && gd.dataset.src) {
  let D = null, city = gd.dataset.city || 'phuket', cat = '', asked = false; const NS = 'http://www.w3.org/2000/svg', M12 = ['ינו', 'פבר', 'מרץ', 'אפר', 'מאי', 'יונ', 'יול', 'אוג', 'ספט', 'אוק', 'נוב', 'דצמ'];
  const head = $('.gh', gd), cards = $('.ga', gd), filt = $('.cg-f', gd), svg = $('.cg-m svg', gd), end = $('.cg-e', gd);
  const s = (t, a, p) => { const e = d.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); p && p.append(e); return e; };
  const map = () => {
    if (!svg || typeof TH === 'undefined') return; svg.setAttribute('viewBox', '16 72 408 740'); svg.setAttribute('preserveAspectRatio', 'xMidYMid meet'); s('path', { d: TH.T, class: 'gm-l' }, svg);
    for (const c of D) { const g = s('g', { class: 'gm-p', transform: `translate(${c.xy[0]} ${c.xy[1]})`, tabindex: 0, role: 'button', 'data-k': c.slug, 'aria-label': c.he }, svg); s('circle', { class: 'h', r: 17 }, g); s('circle', { class: 'c', r: 5 }, g); const left = c.xy[0] > 130; const t = s('text', { x: left ? -13 : 13, y: 5, 'text-anchor': left ? 'start' : 'end', direction: 'rtl' }, g); t.textContent = c.he; g.addEventListener('click', () => pick(c.slug)); g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(c.slug); } }); }
  };
  const card = (c, a, withCity) => { const li = el('li'); li.append(el('h4', '', a.he)); const b = el('button', 'plus'); b.type = 'button'; b.dataset.c = c.he; b.dataset.a = a.he; b.innerHTML = PLUS; li.append(b, el('em', '', withCity ? `${c.he}, ${a.cat}` : a.cat), el('p', '', a.why)); const dl = el('dl'); for (const [k, v] of [['כמה זמן', a.time], ['מתי', a.best], ['טיפ', a.tip]]) if (v) { const r = el('div'); r.append(el('dt', '', k), el('dd', '', v)); dl.append(r); } li.append(dl); return li; };
  const paint = () => {
    const c = D.find(x => x.slug === city); $$('.cg-c button', gd).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === city))); $$('.gm-p', gd).forEach(g => { const on = g.dataset.k === city; g.classList.toggle('on', on); if (on) g.parentNode.append(g); });
    $('.gh h3', gd).textContent = c.he; $('.gh-t > p', gd).textContent = c.hook + '.'; const dl = $('.gh dl', gd); dl.replaceChildren(); const row = (k, v) => { const r = el('div'); r.append(el('dt', '', k), el('dd', '', v)); dl.append(r); };
    row('כמה זמן', c.days); row('איך מגיעים', c.arrive.slice(0, 3).map(a => `מ${a.from}: ${a.how}, ${a.time}`).join('. ') + '.'); row('מתי', c.season); if (c.note) row('חשוב', c.note);
    $('.gh .mb', gd).replaceChildren(...M12.map((m, i) => el('i', c.best_months.includes(i + 1) ? 'y' : '', m)));
    const p = $('.gh-p', gd); p.replaceChildren(); if (c.pic) { const i = new Image(); i.alt = c.alt; i.decoding = 'async'; i.src = base + c.pic; p.append(i, el('small', '', c.alt)); } else if (typeof TH !== 'undefined') { const m = s('svg', { class: 'gh-m', role: 'img', 'aria-label': `${c.he} על המפה` }); p.append(m); spot(m, c.xy, c.he, D.filter(o => o !== c).map(o => [o.he, ...o.xy])); }
    const cats = [...new Set(c.attractions.map(a => a.cat))]; if (!cats.includes(cat)) cat = ''; filt.replaceChildren(...['', ...cats].map(k => { const b = el('button', '', k || 'הכול'); b.type = 'button'; b.setAttribute('aria-pressed', String(k === cat)); b.addEventListener('click', () => { cat = k; paint(); }); return b; }));
    cards.replaceChildren(...c.attractions.filter(a => !cat || a.cat === cat).map(a => card(c, a)));
    const [q, more] = $$('a', end); q.dataset.wa = `היי, נשמח להצעה לחופשה ב${c.he}.`; $('span', q).textContent = `הצעה ל${c.he}`; more.href = base + c.page; more.textContent = `המדריך המלא ל${c.he}`; drawList();
  };
  const pick = k => { city = k; cat = ''; paint(); };
  const load = () => { if (asked) return; asked = true; fetch(gd.dataset.src).then(r => r.json()).then(j => { D = j; map(); paint(); if (want) { pick(want); want = ''; } }).catch(() => { asked = false; }); };
  $$('.cg-c button', gd).forEach(b => b.addEventListener('click', () => { if (D) pick(b.dataset.k); else { city = b.dataset.k; load(); } }));
  let want = ''; d.addEventListener('click', e => { const a = e.target.closest('[data-guide]'); if (!a) return; e.preventDefault(); if (D) pick(a.dataset.guide); else { want = a.dataset.guide; load(); } gd.scrollIntoView({ behavior: 'smooth' }); });
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { o.disconnect(); load(); } }, { rootMargin: '900px' }).observe(gd);
}
/* ---------- small pictures of the map, for places without a photo ---------- */
if (typeof TH !== 'undefined') {
  $$('[data-spot]').forEach(m => { const o = JSON.parse(m.dataset.spot); spot(m, o.xy, o.he, o.near); });
  /* domestic flights: arcs over the country */
  $$('[data-air]').forEach(m => { const D = JSON.parse(m.dataset.air); m.setAttribute('viewBox', '16 72 408 740'); svgEl('path', { d: TH.T, class: 'gm-l' }, m);
    D.f.forEach(([a, b], i) => { const [, x1, y1] = D.p[a], [, x2, y2] = D.p[b], g = svgEl('g', { 'data-f': a + '-' + b }, m), len = Math.hypot(x2 - x1, y2 - y1), side = x1 < x2 ? -1 : 1, cx = (x1 + x2) / 2 + side * (y2 - y1) / (len || 1) * len * .2, cy = (y1 + y2) / 2 - side * (x2 - x1) / (len || 1) * len * .2, q = `M${x1} ${y1}Q${cx} ${cy} ${x2} ${y2}`; svgEl('path', { d: q, class: 'arc' }, g); svgEl('path', { d: q, class: 'fly', style: `animation-delay:${-i * .7}s` }, g); });
    for (const k in D.p) { const [n, x, y] = D.p[k]; svgEl('circle', { cx: x, cy: y, r: 5 }, m); const left = x > 130 || k === 'kbv', t = svgEl('text', { x: x + (left ? 11 : -11), y: y + 5, 'text-anchor': left ? 'end' : 'start', direction: 'rtl' }, m); t.textContent = n; }
    $$('.fl-l li').forEach(l => ['pointerenter', 'pointerleave'].forEach(e => l.addEventListener(e, () => { const g = $(`[data-f="${l.dataset.f}"]`, m); g && g.classList.toggle('on', e === 'pointerenter'); })));
  });
}
/* ---------- which way to each place ---------- */
const toB = $('.to-b');
if (toB) { const go = k => { if (!d.getElementById('to-' + k)) return; $$('article', toB).forEach(a => a.hidden = a.id !== 'to-' + k); $$('.to-c button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.to === k))); }; $$('.to-c button').forEach(b => b.addEventListener('click', () => go(b.dataset.to))); const h = () => { const m = location.hash.match(/^#to-([\w-]+)/); if (m && d.getElementById('to-' + m[1])) { go(m[1]); $('.to').scrollIntoView(); } }; addEventListener('hashchange', h); h(); }

drawList(); refresh();
})();
