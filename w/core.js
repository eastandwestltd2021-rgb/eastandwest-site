/* East & West: covers, header, index, forms. Pages work without it. */
(() => {
const d = document, root = d.documentElement, $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let moving = !calm; try { if (localStorage.ewStill === '1') moving = false; } catch (e) {}
const mover = new Set();
const setMoving = on => { moving = on; root.classList.toggle('motion-off', !on); try { localStorage.ewStill = on ? '0' : '1'; } catch (e) {} mover.forEach(f => f(on)); $$('.still-t').forEach(b => { b.textContent = on ? 'עצירת תנועה' : 'הפעלת תנועה'; b.setAttribute('aria-pressed', String(!on)); }); $$('.still').forEach(b => { b.setAttribute('aria-pressed', String(!on)); b.setAttribute('aria-label', on ? 'עצירת התנועה בתמונות' : 'הפעלת התנועה בתמונות'); b.innerHTML = on ? '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M3 2h3.500v12H3zM9.500 2H13v12H9.500z"/></svg>' : '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M3.500 1.800v12.400L14 8z"/></svg>'; }); };

/* header */
const top = $('.top'), idx = $('.index'), burger = $('.menu-b');
if (top) {
  let last = scrollY, tick = 0;
  const paint = () => { tick = 0; const y = scrollY, open = idx && idx.classList.contains('open'); top.classList.toggle('stuck', y > 40 && !open); if (Math.abs(y - last) > 6) { top.classList.toggle('away', y > last && y > 420 && !open); last = y; } };
  addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(paint); }, { passive: true }); paint();
  let opener = null; const setOpen = on => { idx.classList.toggle('open', on); $$('main,.foot,.dock,.lb,.bar').forEach(e => { e.inert = on; }); burger.setAttribute('aria-expanded', String(on)); burger.setAttribute('aria-label', on ? 'סגירת התפריט' : 'פתיחת התפריט'); root.style.overflow = on ? 'hidden' : ''; top.classList.toggle('over', on); if (on) { top.classList.remove('away', 'stuck'); $$('.index-pic img[data-src]').forEach(im => { im.src = im.dataset.src; im.removeAttribute('data-src'); }); } else paint(); };
  $$('[data-index]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); const on = !idx.classList.contains('open'); if (on) opener = b; setOpen(on); }));
  addEventListener('keydown', e => { if (e.key === 'Escape' && idx.classList.contains('open')) { setOpen(false); (opener && opener.offsetParent ? opener : burger).focus(); } });
  idx.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });
  const pics = {}; $$('.index-pic img').forEach(im => pics[im.dataset.k] = im);
  $$('.index-names a').forEach(a => { const f = () => { $$('.index-pic img.on').forEach(i => i.classList.remove('on')); const im = pics[a.dataset.k]; if (im) im.classList.add('on'); }; a.addEventListener('pointerenter', f); a.addEventListener('focus', f); });
}

/* water: moves only the sea, sampled from the same photo */
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;varying vec2 v;uniform sampler2D I,M;uniform vec4 R;uniform float T,A;uniform sampler2D N;uniform vec4 K;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 u=vec2(R.x+v.x*R.z,R.y+(1.-v.y)*R.w);float m=texture2D(M,u).r;if(m<.02){gl_FragColor=vec4(0.);return;}
float hz=.0;float z=clamp(m,0.,1.);float dep=pow(clamp((u.y-A)/(1.-A),0.,1.),.8);
vec2 q=vec2(u.x*mix(70.,16.,dep),(u.y-A)*mix(420.,46.,dep));
float a=n(q+vec2(T*.55,T*.8))-.5,b=n(q*1.9-vec2(T*.7,T*.35))-.5,c=n(q*.45+vec2(-T*.22,T*.3))-.5;
vec2 o=vec2(a*.0035+c*.004,b*.004+c*.005)*mix(.35,1.5,dep)*z;
vec2 s=u+o;if(texture2D(M,s).r<.35)s=u+o*.15;vec4 tx=texture2D(I,s);m*=smoothstep(.55,1.,min(tx.a,texture2D(I,u).a));if(m<.01){gl_FragColor=vec4(0.);return;}vec3 col=tx.rgb;
float lum=dot(col,vec3(.3,.6,.1));float g=smoothstep(.8,1.05,n(q*vec2(2.2,3.4)+vec2(T*.9,-T*.7))*.62+n(q*1.3-T*.5)*.5);col+=g*lum*lum*.34*vec3(1.,.97,.9)*z;
col*=1.+c*.12*z;if(K.x>0.){float vy=1.-v.y,e=vy-K.x;if(e>-.004){float r=min(1.,e*7.);vec2 w=vec2(v.x+(a*.020+c*.030)*(.35+r),K.x-e*1.05+(b*.05+c*.03)*(.15+r)-K.y);vec4 q2=texture2D(N,vec2(w.x,w.y));float k=q2.a*step(w.y+K.y,K.x)*(1.-smoothstep(.0,.30,e))*.74;col=mix(col,q2.rgb/max(q2.a,.01)*(.62+.5*lum),k);}}gl_FragColor=vec4(col*m,m);}`;
function sea(box, land, cv) {
  const gl = cv.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' }); if (!gl) return;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const L = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(L); gl.vertexAttribPointer(L, 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n), uR = U('R'), uT = U('T'), uA = U('A'), uK = U('K'); gl.uniform1i(U('I'), 0); gl.uniform1i(U('M'), 1); gl.uniform1i(U('N'), 2); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const tex = (u, im) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); };
  let w = 0, h = 0, on = false, raf = 0, last = 0, t0 = performance.now(), A = .5;
  const size = () => { const W = cv.clientWidth, Hh = cv.clientHeight, q = Math.min(devicePixelRatio || 1, 1.5), cs = getComputedStyle(box), iw = +cs.getPropertyValue('--iw'), ih = +cs.getPropertyValue('--ih'), py = +(cs.getPropertyValue('--py') || .5), s = Math.max(W / iw, Hh / ih); w = cv.width = Math.round(W * q); h = cv.height = Math.round(Hh * q); gl.viewport(0, 0, w, h); const vw = W / (iw * s), vh = Hh / (ih * s); gl.uniform4f(uR, (1 - vw) * .5, (1 - vh) * py, vw, vh); if (mir) mirror(); };
  const mir = cv.dataset.mirror, nm = mir && $('.cv-name', box), mg = nm && $('.mega', nm); let wl = 0; const mgp = mg ? getComputedStyle(mg).marginTop.replace('-', '') : 0;
  // the name is drawn once more into a texture, so the water can reflect it
  const mirror = () => { const B = box.getBoundingClientRect(), cs = getComputedStyle(box), F = parseFloat(getComputedStyle(nm).fontSize), iw = +cs.getPropertyValue('--iw'), ih = +cs.getPropertyValue('--ih'), py = +cs.getPropertyValue('--py'), by = +cs.getPropertyValue('--by'), s = Math.max(B.width / iw, B.height / ih), y = (B.height - ih * s) * py + by * ih * s; wl = y / B.height; const c = d.createElement('canvas'), k = Math.min(1, 1400 / B.width); c.width = B.width * k; c.height = B.height * k; const x = c.getContext('2d'); x.scale(k, k); x.font = `900 ${F}px EWT`; x.textAlign = 'center'; const g = x.createLinearGradient(0, y - F * .66, 0, y); g.addColorStop(0, '#FFE9A3'); g.addColorStop(.5, '#FFC46B'); g.addColorStop(1, '#FF7A5C'); x.fillStyle = g; x.fillText(mir, B.width * (+cs.getPropertyValue('--x0') + +cs.getPropertyValue('--x1')) / 2, y); tex(2, c); };
  const draw = t => { raf = 0; if (!on || !moving) return; raf = requestAnimationFrame(draw); if (t - last < 31) return; last = t; gl.uniform1f(uT, (t - t0) / 1000); gl.uniform1f(uA, A); if (mir && wl) { const B = box.getBoundingClientRect(), r = mg.getBoundingClientRect(), o0 = B.top + nm.offsetTop; gl.uniform4f(uK, wl, (r.top + parseFloat(mgp) - o0) / B.height, 0, 0); } else gl.uniform4f(uK, 0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const go = () => { if (on && moving && !raf) raf = requestAnimationFrame(draw); };
  const phone = matchMedia('(max-width:760px)').matches, m = new Image(); m.onload = () => {
    const c = d.createElement('canvas'); c.width = 8; c.height = 64; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(m, 0, 0, 8, 64); const px = x.getImageData(0, 0, 8, 64).data; for (let y = 0; y < 64; y++) { let v = 0; for (let i = 0; i < 8; i++) v = Math.max(v, px[(y * 8 + i) * 4]); if (v > 60) { A = y / 64; break; } }
    const start = async () => { if (mir) try { await d.fonts.load('900 80px EWT', mir); } catch (e) {} try { tex(0, land); tex(1, m); } catch (e) { return; } size(); new ResizeObserver(size).observe(box); new IntersectionObserver(e => { on = e[0].isIntersecting; go(); }).observe(box); mover.add(go); cv.classList.add('on'); };
    if (land.complete && land.naturalWidth) start(); else land.addEventListener('load', start, { once: true });
  }; m.src = phone ? cv.dataset.mmask : cv.dataset.mask;
}

/* covers: the name rises on arrival, sets while scrolling, and the layers part slightly with the pointer */
const covers = [];
$$('[data-cv]').forEach(box => {
  const land = $('.cv-land img', box), cv = $('.cv-sea', box), boat = $('.cv-boat', box);
  const o = { box, front: $('.cv-front', box), name: $('.cv-name', box), sky: $('.cv-sky', box), land: $('.cv-land', box), cv, boat, on: true }; covers.push(o);
  new IntersectionObserver(e => { o.on = e[0].isIntersecting; }).observe(box);
  if (boat) {
    const [bx, by, bw, bh] = boat.dataset.boat.split(',').map(Number), mm = boat.dataset.m.split(',').map(Number);
    const place = () => { const r = box.getBoundingClientRect(), cs = getComputedStyle(box), iw = +cs.getPropertyValue('--iw'), ih = +cs.getPropertyValue('--ih'), py = +(cs.getPropertyValue('--py') || .5), k = +(cs.getPropertyValue('--k') || 1), Hk = r.height * k, s = Math.max(r.width / iw, Hk / ih), ph = matchMedia('(max-width:760px)').matches; let x = bx, y = by, w = bw, h = bh; if (ph) { const [a, b, c, e] = mm; x = (bx - a) / (b - a); w = bw / (b - a); y = (by - c) / (e - c); h = bh / (e - c); } const ox = (r.width - iw * s) / 2, oy = r.height - Hk + (Hk - ih * s) * py; boat.style.cssText = `inset:auto;left:${ox + x * iw * s}px;top:${oy + y * ih * s}px;width:${w * iw * s}px;height:${h * ih * s}px`; };
    place(); new ResizeObserver(place).observe(box);
  }
  if (cv && !calm) { const go = () => sea(box, land, cv); 'requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 1200 }) : setTimeout(go, 300); }
});
let mx = 0, my = 0, tx = 0, ty = 0;
if (matchMedia('(hover:hover)').matches) addEventListener('pointermove', e => { tx = e.clientX / innerWidth - .5; ty = e.clientY / innerHeight - .5; }, { passive: true });
const t3 = (el, x, y, r) => { if (el) el.style.transform = `translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,0)` + (r ? ` rotate(${r.toFixed(3)}deg)` : ''); };
const loop = t => {
  requestAnimationFrame(loop); if (d.hidden) return; mx += (tx - mx) * .06; my += (ty - my) * .06;
  for (const o of covers) { if (!o.on || o.box.dataset.cv === 'card') continue; const r = o.box.getBoundingClientRect(), p = Math.max(0, Math.min(1.1, -r.top / r.height)), H = r.height, k = moving ? 1 : 0;
    t3(o.name, -mx * 10 * k, p * H * .34); t3(o.sky, -mx * 18 * k, p * H * .16); t3(o.land, 0, p * H * .04); t3(o.cv, 0, p * H * .04); if (o.front) t3(o.front, mx * 8 * k, p * H * .04 + Math.sin(t / 1300) * 1.6 * k);
    if (o.boat) t3(o.boat, mx * 9 * k + Math.sin(t / 2600) * 2.2 * k, p * H * .04 + Math.sin(t / 1500) * 3 * k, Math.sin(t / 1900) * .55 * k); }
};
if (!calm) requestAnimationFrame(loop);
$$('.still, .still-t').forEach(b => b.addEventListener('click', () => setMoving(!moving))); setMoving(moving);
window.EW = { $, $$, calm, covers, get moving() { return moving; }, setMoving, onMove: f => mover.add(f), WA: 'https://wa.me/972555635730' };
})();
