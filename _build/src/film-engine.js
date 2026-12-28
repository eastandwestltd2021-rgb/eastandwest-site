/* The picture engine: WebGL kit, the lagoon (one photo relit from day to sunset to night, with true reflections),
   the globe, the ten places and the cloud layer. Recovered from the bundle that was live before, so the names inside are short.
   The director that decides what is shown, and how calmly, is film.js. */
var U = (e, t = 0, c = 1) => (e < t ? t : e > c ? c : e),
  Y = (e, t, c) => e + (t - e) * c,
  w = (e, t, c) => ((c = U((c - e) / (t - e))), c * c * (3 - 2 * c));
function de(e) {
  let t = e.getContext("webgl2", { alpha: !1, antialias: !1, powerPreference: "high-performance", preserveDrawingBuffer: !!window.__shot });
  if (!t) return null;
  let c = t.getExtension("EXT_texture_filter_anisotropic"),
    r = (a, n) => {
      let o = t.createShader(a);
      if (
        (t.shaderSource(
          o,
          `#version 300 es
precision highp float;precision highp sampler2D;
` + n,
        ),
        t.compileShader(o),
        !t.getShaderParameter(o, t.COMPILE_STATUS) && !t.isContextLost())
      )
        throw new Error(
          t.getShaderInfoLog(o) +
            `
` +
            n
              .split(
                `
`,
              )
              .map((s, f) => f + 3 + " " + s)
              .join(
                `
`,
              )
              .slice(0, 6e3),
        );
      return o;
    },
    F = (a, n) => {
      let o = t.createProgram();
      if (
        (t.attachShader(o, r(t.VERTEX_SHADER, a)),
        t.attachShader(o, r(t.FRAGMENT_SHADER, n)),
        t.bindAttribLocation(o, 0, "a"),
        t.linkProgram(o),
        !t.getProgramParameter(o, t.LINK_STATUS) && !t.isContextLost())
      )
        throw new Error(t.getProgramInfoLog(o));
      let s = {},
        f = t.getProgramParameter(o, t.ACTIVE_UNIFORMS);
      for (let l = 0; l < f; l++) {
        let i = t.getActiveUniform(o, l);
        s[i.name.replace("[0]", "")] = [t.getUniformLocation(o, i.name), i.type, i.size];
      }
      return { p: o, u: s };
    },
    I = null,
    D = (a, n = {}) => {
      I !== a && (t.useProgram(a.p), (I = a));
      let o = 0;
      for (let s in a.u) {
        let [f, l] = a.u[s],
          i = n[s];
        if (l === t.SAMPLER_2D) {
          (t.activeTexture(t.TEXTURE0 + o), t.bindTexture(t.TEXTURE_2D, i ? i.t || i : null), t.uniform1i(f, o++));
          continue;
        }
        i !== void 0 &&
          (l === t.FLOAT
            ? Array.isArray(i) || i.length
              ? t.uniform1fv(f, i)
              : t.uniform1f(f, i)
            : l === t.FLOAT_VEC2
              ? t.uniform2fv(f, i)
              : l === t.FLOAT_VEC3
                ? t.uniform3fv(f, i)
                : l === t.FLOAT_VEC4
                  ? t.uniform4fv(f, i)
                  : l === t.FLOAT_MAT3
                    ? t.uniformMatrix3fv(f, !1, i)
                    : (l === t.INT || l === t.BOOL) && t.uniform1i(f, i));
      }
    },
    k = (a, n = {}) => {
      let o = t.createTexture();
      (t.activeTexture(t.TEXTURE15),
        t.bindTexture(t.TEXTURE_2D, o),
        t.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!n.pre),
        t.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL, t.NONE),
        n.data
          ? t.texImage2D(t.TEXTURE_2D, 0, n.f || t.RGBA8, n.w, n.h, 0, n.ff || t.RGBA, n.ty || t.UNSIGNED_BYTE, n.data)
          : t.texImage2D(t.TEXTURE_2D, 0, t.RGBA8, t.RGBA, t.UNSIGNED_BYTE, a));
      let s = n.repeat ? t.REPEAT : t.CLAMP_TO_EDGE;
      return (
        t.texParameteri(t.TEXTURE_2D, t.TEXTURE_WRAP_S, n.rs ? t.REPEAT : s),
        t.texParameteri(t.TEXTURE_2D, t.TEXTURE_WRAP_T, s),
        t.texParameteri(t.TEXTURE_2D, t.TEXTURE_MAG_FILTER, t.LINEAR),
        t.texParameteri(t.TEXTURE_2D, t.TEXTURE_MIN_FILTER, n.mip === !1 ? t.LINEAR : t.LINEAR_MIPMAP_LINEAR),
        n.mip !== !1 && t.generateMipmap(t.TEXTURE_2D),
        c && n.aniso && t.texParameterf(t.TEXTURE_2D, c.TEXTURE_MAX_ANISOTROPY_EXT, n.aniso),
        { t: o, w: n.w || a.naturalWidth || a.width, h: n.h || a.naturalHeight || a.height }
      );
    },
    C = (a) => a && t.deleteTexture(a.t || a),
    G = (a) =>
      new Promise((n, o) => {
        let s = new Image();
        ((s.decoding = "async"),
          (s.onload = () =>
            s.decode
              ? s.decode().then(
                  () => n(s),
                  () => n(s),
                )
              : n(s)),
          (s.onerror = () => o(new Error("image " + a))),
          Promise.resolve(window.EWPACK ? EWPACK(a) : a).then((f) => {
            s.src = f;
          }));
      }),
    R = (a) => (window.EWPACK ? G(a + ".webp") : G(a + ".avif").catch(() => G(a + ".webp"))),
    T = (a, n, o, s) => {
      let f = t.createVertexArray();
      t.bindVertexArray(f);
      let l = t.createBuffer();
      (t.bindBuffer(t.ARRAY_BUFFER, l),
        t.bufferData(t.ARRAY_BUFFER, a, t.STATIC_DRAW),
        t.enableVertexAttribArray(0),
        t.vertexAttribPointer(0, n, t.FLOAT, !1, 0, 0));
      let i = a.length / n,
        y = 0;
      if (o) {
        let B = t.createBuffer();
        (t.bindBuffer(t.ELEMENT_ARRAY_BUFFER, B),
          t.bufferData(t.ELEMENT_ARRAY_BUFFER, o, t.STATIC_DRAW),
          (i = o.length),
          (y = o instanceof Uint32Array ? t.UNSIGNED_INT : t.UNSIGNED_SHORT));
      }
      return (s && s(t), t.bindVertexArray(null), { v: f, n: i, ix: y });
    },
    h = T(new Float32Array([-1, -1, 3, -1, -1, 3]), 2),
    N = T(new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), 2),
    S = (a, n) => {
      let o = new Float32Array((a + 1) * (n + 1) * 2),
        s = new Uint32Array(a * n * 6),
        f = 0;
      for (let l = 0; l <= n; l++) for (let i = 0; i <= a; i++) ((o[f++] = i / a), (o[f++] = l / n));
      f = 0;
      for (let l = 0; l < n; l++)
        for (let i = 0; i < a; i++) {
          let y = l * (a + 1) + i,
            B = y + 1,
            E = y + a + 1,
            L = E + 1;
          ((s[f++] = y), (s[f++] = E), (s[f++] = B), (s[f++] = B), (s[f++] = E), (s[f++] = L));
        }
      return T(o, 2, s);
    },
    d = (a, n) => {
      let o = n.reduce((l, i) => l + i, 0) * 4,
        s = t.createBuffer(),
        f = T(new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), 2, null, () => {
          (t.bindBuffer(t.ARRAY_BUFFER, s), t.bufferData(t.ARRAY_BUFFER, a, t.DYNAMIC_DRAW));
          let l = 0;
          n.forEach((i, y) => {
            (t.enableVertexAttribArray(y + 1), t.vertexAttribPointer(y + 1, i, t.FLOAT, !1, o, l), t.vertexAttribDivisor(y + 1, 1), (l += i * 4));
          });
        });
      return ((f.b = s), (f.c = (a.length * 4) / o), f);
    },
    P = (a, n) => {
      (t.bindVertexArray(a.v),
        n !== void 0
          ? t.drawArraysInstanced(t.TRIANGLES, 0, a.n, n)
          : a.ix
            ? t.drawElements(t.TRIANGLES, a.n, a.ix, 0)
            : t.drawArrays(t.TRIANGLES, 0, a.n));
    },
    v = () => {
      let a = { t: null, fb: t.createFramebuffer(), w: 0, h: 0 };
      a.size = (o, s) => {
        (a.w === o && a.h === s) || (C(a.t), (a.w = o), (a.h = s), (a.t = k(null, { data: null, w: o, h: s, mip: !1 })));
      };
      let n = a.size;
      return (
        (a.size = (o, s) => {
          if (((o = Math.max(2, o | 0)), (s = Math.max(2, s | 0)), a.w === o && a.h === s)) return;
          a.t && t.deleteTexture(a.t);
          let f = t.createTexture();
          (t.activeTexture(t.TEXTURE15),
            t.bindTexture(t.TEXTURE_2D, f),
            t.texImage2D(t.TEXTURE_2D, 0, t.RGBA8, o, s, 0, t.RGBA, t.UNSIGNED_BYTE, null));
          for (let [l, i] of [
            [t.TEXTURE_WRAP_S, t.CLAMP_TO_EDGE],
            [t.TEXTURE_WRAP_T, t.CLAMP_TO_EDGE],
            [t.TEXTURE_MIN_FILTER, t.LINEAR_MIPMAP_LINEAR],
            [t.TEXTURE_MAG_FILTER, t.LINEAR],
          ])
            t.texParameteri(t.TEXTURE_2D, l, i);
          (t.generateMipmap(t.TEXTURE_2D),
            t.bindFramebuffer(t.FRAMEBUFFER, a.fb),
            t.framebufferTexture2D(t.FRAMEBUFFER, t.COLOR_ATTACHMENT0, t.TEXTURE_2D, f, 0),
            t.bindFramebuffer(t.FRAMEBUFFER, null),
            (a.t = f),
            (a.w = o),
            (a.h = s));
        }),
        a
      );
    },
    x = (a) => {
      (t.bindFramebuffer(t.FRAMEBUFFER, a ? a.fb : null), t.viewport(0, 0, a ? a.w : e.width, a ? a.h : e.height));
    };
  return (
    t.disable(t.DEPTH_TEST),
    t.disable(t.CULL_FACE),
    t.enable(t.BLEND),
    t.blendFunc(t.ONE, t.ONE_MINUS_SRC_ALPHA),
    {
      gl: t,
      program: F,
      use: D,
      tex: k,
      drop: C,
      image: G,
      pic: R,
      vao: T,
      full: h,
      quad: N,
      grid: S,
      inst: d,
      draw: P,
      target: v,
      to: x,
      noise: (a = 256) => {
        let n = (i, y, B) => {
            let E = new Float32Array(a * a),
              L = 1,
              u = y,
              p = i;
            for (let A = 0; A < B; A++) {
              let O = new Float32Array(u * u);
              for (let H = 0; H < u * u; H++) ((p = (p * 16807) % 2147483647), (O[H] = p / 2147483647));
              for (let H = 0; H < a; H++)
                for (let lt = 0; lt < a; lt++) {
                  let Mt = (lt / a) * u,
                    wt = (H / a) * u,
                    K = Mt | 0,
                    it = wt | 0,
                    j = Mt - K,
                    Q = wt - it;
                  ((j = j * j * j * (j * (j * 6 - 15) + 10)), (Q = Q * Q * Q * (Q * (Q * 6 - 15) + 10)));
                  let yt = (K + 1) % u,
                    ft = (it + 1) % u;
                  E[H * a + lt] +=
                    L * ((O[it * u + K] * (1 - j) + O[it * u + yt] * j) * (1 - Q) + (O[ft * u + K] * (1 - j) + O[ft * u + yt] * j) * Q);
                }
              ((L *= 0.55), (u *= 2));
            }
            let g = 1e9,
              _ = -1e9;
            for (let A of E) (A < g && (g = A), A > _ && (_ = A));
            for (let A = 0; A < E.length; A++) E[A] = (E[A] - g) / (_ - g);
            return E;
          },
          o = n(7, 4, 6),
          s = n(91, 6, 5),
          f = new Uint8Array(a * a * 4),
          l = (i, y) => o[((y + a) % a) * a + ((i + a) % a)];
        for (let i = 0; i < a; i++)
          for (let y = 0; y < a; y++) {
            let B = (i * a + y) * 4;
            ((f[B] = l(y, i) * 255),
              (f[B + 1] = U((l(y + 1, i) - l(y - 1, i)) * 5 + 0.5) * 255),
              (f[B + 2] = U((l(y, i + 1) - l(y, i - 1)) * 5 + 0.5) * 255),
              (f[B + 3] = s[i * a + y] * 255));
          }
        return k(null, { data: f, w: a, h: a, repeat: !0, aniso: 8 });
      },
    }
  );
}
var ae = `uniform vec4 uP;uniform vec3 uC;uniform vec2 uA;uniform float uM;
vec3 view(vec3 w){w.y*=uM;vec3 v=w-uC;return vec3(v.x,v.y*uA.x-v.z*uA.y,v.y*uA.y+v.z*uA.x);}
vec4 clip(vec3 v){return vec4(uP.x*v.x+uP.z*v.z,uP.y*v.y+uP.w*v.z,0.,v.z);}`,
  Kt = `uniform float T,t;uniform vec3 uSun,uMoon;uniform sampler2D uN;out vec4 o;
#define lin(c) pow(c,vec3(2.2))
vec3 out3(vec3 c){c=max(c,0.);vec3 k=max(c-.72,0.);c=min(c,vec3(.72))+.28*(1.-exp(-k/.28));return pow(c,vec3(1./2.2));}
float sat(float x){return clamp(x,0.,1.);}
float aS(){return smoothstep(.03,.30,T);} float aN(){return smoothstep(.47,.74,T);}
vec3 tod(vec3 d,vec3 s,vec3 n){return mix(mix(d,s,aS()),n,aN());}
vec3 hazeC(){return tod(vec3(.30,.44,.62),vec3(1.,.36,.12),vec3(.006,.030,.045));}`,
  ze =
    Kt +
    `in vec2 v;uniform vec4 uP,uS;uniform vec2 uA;uniform vec3 uI;uniform float uM,uPx;uniform sampler2D uK;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 grad(float e){vec3 a=vec3(1.05,.50,.13),b=vec3(.90,.21,.09),c=vec3(.42,.095,.16),d=vec3(.075,.055,.17),f=vec3(.014,.026,.085);float x=sat(e);
 return x<.10?mix(a,b,x/.10):x<.27?mix(b,c,(x-.10)/.17):x<.52?mix(c,d,(x-.27)/.25):mix(d,f,sat((x-.52)/.4));}
void main(){vec2 q=vec2((v.x-uP.z)/uP.x,(v.y-uP.w)/uP.y);vec3 d=normalize(vec3(q.x,q.y*uA.x+uA.y,uA.x-q.y*uA.y));d.y*=uM;float e=max(d.y,0.);
 vec2 p=vec2(.5+d.x/max(d.z,.02)*uI.x,uI.z-d.y/max(d.z,.02)*uI.y),u=(p-uS.xy)*uS.zw;float in_=smoothstep(-.12,.12,u.y)*step(.02,d.z);
 vec2 w=vec2(.034*sin(t*.047),0.);vec3 ph=lin(texture(uK,clamp(u+w*(1.-u.y),vec2(.001),vec2(.999))).rgb);float cm=smoothstep(.09,.62,ph.r)*in_;
 vec3 day=mix(vec3(.10,.22,.50),ph*1.04,in_);
 float sd=dot(d,uSun),g1=pow(max(sd,0.),7.),g2=pow(max(sd,0.),60.),g3=pow(max(sd,0.),900.);float up=smoothstep(-.06,.05,uSun.y);
 vec3 s0=grad(e*1.12+(1.-g1)*.045);vec3 lit=mix(vec3(1.,.30,.20),vec3(1.15,.70,.30),g1),shade=mix(vec3(.16,.07,.17),vec3(.50,.13,.12),g1);float th=smoothstep(.25,.95,cm);
 vec3 cl=mix(lit,shade,smoothstep(.30,.95,cm)*.92);float eg=1.-abs(2.*cm-1.);cl+=lit*eg*eg*(.10+.55*g1);vec3 sun=mix(s0,cl,cm*(.88-.25*g1));sun*=mix(.70,1.,g1);float ds=smoothstep(.34,.55,T);sun*=mix(vec3(1.),vec3(.66,.52,.80),ds);sun+=vec3(1.,.42,.12)*g1*.18*up+vec3(1.,.58,.2)*g2*.55*up;float disc=smoothstep(.99955,.99972,sd);sun+=vec3(1.5,1.15,.6)*(disc*2.+g3*.9)*up*(1.-cm*.45);
 float dusk=1.-smoothstep(.66,.92,T);vec3 n0=mix(vec3(.010,.050,.072),vec3(.0016,.0085,.022),smoothstep(0.,.42,e));n0=mix(n0,vec3(.0009,.004,.013),smoothstep(.4,1.,e));n0+=vec3(.16,.05,.035)*dusk*exp(-e*9.)*(.35+.65*pow(max(dot(normalize(d.xz),normalize(uSun.xz)),0.),6.));
 float az=atan(d.x,d.z),el=asin(clamp(d.y,-1.,1.));vec3 st=vec3(0.);for(int i=0;i<3;i++){float k=i==0?34.:i==1?62.:105.;vec2 c=vec2(az*cos(el*.9),el)*k+float(i)*17.3,ic=floor(c),f=fract(c)-.5;float r=h1(ic),r2=h1(ic+7.7);vec2 off=vec2(h1(ic+3.1),h1(ic+9.2))*.7-.35;float ds=length(f-off)/k;float mag=pow(r,i==0?16.:i==1?18.:14.);float tw=.72+.28*sin(t*(1.2+r2*2.6)+r2*40.);float s=exp(-pow(ds/(uPx*(.52+mag*.70)),2.));st+=s*mag*tw*mix(vec3(.62,.80,1.),vec3(1.,.86,.66),r2)*(i==0?1.7:1.1);}
 vec3 mn=normalize(vec3(.62,.42,-.66));float band=exp(-pow(dot(d,mn)/.17,2.));vec2 mu=vec2(az,el)*.55;float dust=texture(uN,mu*1.3).r*.6+texture(uN,mu*3.7).a*.4;vec3 mw=band*(vec3(.018,.030,.046)*smoothstep(.25,.9,dust)+vec3(.022,.014,.012)*smoothstep(.55,.95,dust));
 float md=dot(d,uMoon),mr=acos(clamp(md,-1.,1.));float R=.0265,mdisc=smoothstep(R,R-uPx*1.6,mr);vec3 mx=normalize(cross(vec3(0,1,0),uMoon)),my=cross(uMoon,mx);vec2 ml=vec2(dot(d,mx),dot(d,my))/R;float mar=texture(uN,ml*.21+.37).r*.65+texture(uN,ml*.52+.1).a*.35;vec3 moon=vec3(1.,.93,.78)*mix(.50,1.12,smoothstep(.28,.72,mar))*(1.-.22*dot(ml,ml));
 float veil=cm*(1.-smoothstep(.75,1.,T)*.55);vec3 ngt=n0+(st*(1.-dusk*.8)+mw)*(1.-veil*.85)*(1.-exp(-mr*9.)*.0-.9*exp(-mr*mr*220.));ngt=mix(ngt,vec3(.010,.026,.038)+vec3(.055,.060,.060)*exp(-mr*5.),veil*.5);ngt+=vec3(.42,.40,.34)*exp(-mr*mr*900.)*.22+vec3(.10,.13,.15)*exp(-mr*5.5)*.32;ngt=mix(ngt,moon,mdisc);
 vec3 c=tod(day,sun,ngt);c+=(h1(gl_FragCoord.xy*.013+fract(t))-.5)*.0022;o=vec4(out3(c),1.);}`,
  Fe =
    ae +
    `layout(location=0)in vec2 a;uniform vec4 uI2;uniform vec4 uX;uniform sampler2D uG;uniform float uLim,uFlat;out vec2 u,pp;out vec3 w;
void main(){vec2 p=vec2(mix(uX.x,uX.y,a.x),mix(uX.z,uLim,a.y));u=vec2(a.x,(p.y-uX.z)/(uX.w-uX.z));pp=p;float q=textureLod(uG,p,0.).b*.075;q=.0068+.0125*(1.-exp(-q*52.));float z=uFlat>0.?uFlat:1./q;w=vec3((p.x-.5)/uI2.x*z,(uI2.z-p.y)/uI2.y*z+uI2.w,z);gl_Position=clip(view(w));}`,
  Pe =
    Kt +
    `in vec2 u,pp;in vec3 w;uniform sampler2D uL,uG;uniform vec4 uQ[5];uniform float uCut;
void main(){vec4 c=texture(uL,u);float a=c.a;if(uCut>0.)a*=1.-smoothstep(uCut-.0012,uCut+.0012,pp.y);if(a<.004)discard;vec3 l=lin(c.rgb),g=texture(uG,pp).rgb;vec2 nn=g.rg*2.-1.;vec3 N=normalize(vec3(nn.x,nn.y,-sqrt(max(.04,1.-dot(nn,nn)))));float L=dot(l,vec3(.25,.65,.10));
 vec3 al=mix(l,vec3(L),.15);
 vec3 gp=vec3(7.5,5.,74.),ld=gp-w;float dl=length(ld);ld/=dl;float up=smoothstep(-.06,.03,uSun.y);float wr=sat((dot(N,normalize(vec3(ld.x,ld.y*.5+.1,ld.z*.25)))+.10)/1.10);
 float ds=smoothstep(.34,.55,T);vec3 sun=al*mix(vec3(.17,.115,.165),vec3(.055,.050,.095),ds)+(al+.010)*vec3(4.2,1.45,.42)*pow(wr,2.6)*(.05+1.25*exp(-dl*.030))*mix(.22,1.,up);float hz=1.-exp(-w.z*.0050);sun=mix(sun,mix(vec3(.26,.10,.13),vec3(1.05,.36,.12),exp(-dl*.026))*mix(vec3(1.),vec3(.45,.36,.60),ds),sat(hz*(.10+.80*exp(-dl*.028))));
 vec3 md=normalize(vec3(uMoon.x*.6-.25,uMoon.y+.35,-.35));vec3 ngt=al*vec3(.020,.050,.066)+al*vec3(.16,.27,.32)*pow(sat(dot(N,md)),1.4)*.62;ngt=mix(ngt,vec3(.008,.036,.050),sat(1.-exp(-w.z*.0034)));
 vec3 lamp=vec3(0.);for(int i=0;i<5;i++){vec3 d=uQ[i].xyz-w;float r=length(d);lamp+=uQ[i].w*sat((dot(N,d/r)+.25)/1.25)/(1.+r*r*.0042);}ngt+=(al*1.25+.006)*lamp*vec3(1.6,.58,.16);
 float gs=smoothstep(.5765,.5800,pp.y)*smoothstep(.580,.584,pp.x)*(1.-smoothstep(.612,.618,pp.x))*(1.-step(.35,g.b));float sm=smoothstep(.04,.20,T)*gs;sun=mix(sun,mix(vec3(1.05,.52,.18),vec3(.34,.14,.20),ds),sm);ngt=mix(ngt,vec3(.010,.045,.062),sm);
 vec3 r=tod(l,sun,ngt);o=vec4(out3(r)*a,a);}`,
  _e =
    ae +
    "layout(location=0)in vec2 a;out vec2 w;void main(){float z=mix(uC.z+.75,1500.,a.y),x=(a.x-.5)*mix(9.,5200.,a.y);w=vec2(x+uC.x,z);gl_Position=clip(view(vec3(w.x,0.,w.y)));}",
  Se =
    Kt +
    `in vec2 w;uniform sampler2D uR,uL;uniform vec4 uP,uX,uI2;uniform vec3 uC;uniform vec2 uV;uniform float uPh;uniform vec4 uQ[5];
void main(){vec3 D=vec3(w.x,0.,w.y)-uC;float dist=length(D);vec3 vd=D/dist;
 vec2 a1=texture(uN,w*vec2(.021,.038)+vec2(t*.006,t*.011),1.6).gb-.5,a2=texture(uN,w*vec2(.066,.112)+vec2(-t*.013,t*.016),1.3).gb-.5,a3=texture(uN,w*vec2(.21,.33)+vec2(t*.030,-t*.022),.8).gb-.5;float cr=texture(uN,w*vec2(.022,.034)+t*.006,1.).r;
 float nr=sat(1.18-dist/62.);float A=mix(.26,.19,aS())*mix(.16,1.,nr*nr);vec2 s=(a1*1.25+a2*.95+a3*.42)*A;vec3 N=normalize(vec3(-s.x,1.,-s.y));float ct=sat(-dot(vd,N));float Fr=sat(.026+.974*pow(1.-ct,4.2));
 vec2 sc=gl_FragCoord.xy*uV;float gz=clamp(7.*uC.y/dist,.12,1.);vec2 of=vec2(uP.x*s.x*gz*.8,uP.y*s.y*.62);float sp=uP.y*mix(.0035,.020,nr*nr);vec4 R=vec4(0.);float ws=0.;for(int i=0;i<7;i++){float k=(float(i)-3.)/3.,g=exp(-k*k*1.7);vec2 q=sc+of*(1.+.35*k)+vec2(0.,k*sp);vec4 x=texture(uR,clamp(q,.003,.997),1.1);R+=vec4(lin(x.rgb),x.a)*g;ws+=g;}R/=ws;vec3 rf=R.rgb;
 vec3 body=tod(mix(vec3(.010,.115,.105),vec3(.020,.235,.205),cr),mix(vec3(.012,.022,.040),vec3(.030,.044,.062),cr),mix(vec3(.0010,.009,.014),vec3(.0024,.020,.026),cr));
 vec3 c=mix(body,rf*mix(1.,1.25,aN()),mix(Fr,max(Fr,.42),max(aS(),aN())));vec3 rd=reflect(vd,N);float sg=pow(sat(dot(rd,uSun)),520.)*smoothstep(-.03,.04,uSun.y);c+=vec3(3.0,1.45,.50)*sg*aS()*(1.-aN());float mg=pow(sat(dot(rd,uMoon)),240.);c+=vec3(.62,.66,.62)*mg*aN()*.34;
 for(int i=0;i<5;i++){vec3 L=normalize(uQ[i].xyz-vec3(w.x,0.,w.y));c+=vec3(1.9,.72,.19)*uQ[i].w*pow(sat(dot(rd,L)),90.)*aN()*.16;}
 vec2 pz=vec2(.5+(w.x/w.y)*uI2.x,uI2.z+(uI2.w/w.y)*uI2.y),pu=(pz-uX.xz)/(uX.yw-uX.xz);float ins=smoothstep(-.10,-.02,pu.x)*smoothstep(1.10,1.02,pu.x)*smoothstep(1.06,.99,pu.y);float dep=sat((pz.y-.6053)/.36);vec2 wo=vec2(a2.x*.012+a1.x*.016,a2.y*.010+a1.y*.016)*mix(.12,1.2,dep);vec3 ph=lin(texture(uL,clamp(pu+wo,.002,.998)).rgb);float lm=dot(ph,vec3(.3,.6,.1));ph*=1.+(cr-.5)*.20;ph+=smoothstep(.60,.88,texture(uN,w*vec2(.62,.95)+vec2(t*.05,t*.03)).r)*lm*lm*1.0*dep;
 float pw=uPh*ins*(1.-smoothstep(.02,.24,T));c=mix(c,ph,pw);c=mix(c,rf*(.62+1.1*lm),sat(R.a*1.1)*pw*.62*(1.-smoothstep(.03,.27,pz.y-.6053)));
 c=mix(c,hazeC(),sat(1.-exp(-max(dist-70.,0.)*.0013))*.6);o=vec4(out3(c),1.);}`,
  Be =
    ae +
    "layout(location=0)in vec2 a;uniform vec4 uB;uniform vec2 uZ;out vec2 u;out vec2 w;void main(){u=vec2(a.x,1.-a.y);vec3 p=vec3(uB.x+(a.x-.5)*uB.z,uB.y+a.y*uB.w+uZ.y,uZ.x);w=p.xy;gl_Position=clip(view(p));}",
  Ce =
    Kt +
    `in vec2 u,w;uniform sampler2D uT0,uT1,uT2;uniform float uSw;
void main(){vec4 a0=texture(uT0,u);float d1=aS(),d2=aN();vec4 a1=d1>.001&&d2<.999?texture(uT1,u):a0,a2=d2>.001?texture(uT2,u):a0;float wave=(texture(uN,vec2(w.x*.05+t*.02,t*.03),1.).r-.5)*.42;float cut=smoothstep(wave-.10,wave+.12,w.y);
 float al=a0.a;float ds=smoothstep(.34,.55,T);vec3 r=tod(lin(a0.rgb),lin(a1.rgb)*mix(vec3(1.),vec3(.74,.62,.68),ds),lin(a2.rgb)*(1.+.06*sin(t*5.1)*sin(t*3.3)));float L=dot(r,vec3(.3,.6,.1));float sx=w.x*.86+w.y*.42-uSw;r+=vec3(1.7,1.35,.78)*exp(-sx*sx*.10)*(.10+L*.9)*.55+vec3(1.5,1.2,.7)*exp(-sx*sx*1.4)*L*.5;
 float hb=textureLod(uT0,u,5.2).a*.55+textureLod(uT0,u,6.6).a*.45;vec2 e=min(u,1.-u);hb*=smoothstep(0.,.06,e.x)*smoothstep(0.,.10,e.y);vec3 gl=tod(vec3(0.),vec3(.42,.15,.04),vec3(.50,.22,.06))*hb*.62*cut;float a=al*cut;o=vec4(out3(r)*a+gl*(1.-a),a);}`,
  Ne =
    ae +
    `layout(location=0)in vec2 a;layout(location=1)in vec4 A;layout(location=2)in vec4 B;uniform float t,T,uOn,uAsp;uniform vec4 uOne;out vec2 l;out vec3 k;flat out float vr;out float hz;
void main(){float H=16.+A.y*1.02,y=mod(A.w*H+t*A.z,H)-1.5,on=smoothstep(B.z,B.z+.07,T)*uOn;float sw=sin(t*.31+B.w*31.),s2=sin(t*.53+B.w*17.);vec3 p=vec3(A.x+sw*.55+s2*.25+y*.02*sin(B.w*9.),y,A.y);if(uOne.w>0.){p=uOne.xyz;on=uOn;}
 float f=smoothstep(-1.5,1.8,y)*(1.-smoothstep(.86*H,H,y));if(uOne.w>0.)f=1.;vec3 v=view(p);float sz=uOne.w>0.?uOne.w:B.x;vec2 c=(a-.5)*2.5;float r=sw*.07+s2*.04;vec2 q=vec2(c.x*uAsp*cos(r)-c.y*sin(r)*1.,c.x*uAsp*sin(r)+c.y*cos(r));q.y*=uM;v.xy+=q*sz;l=c;float near=smoothstep(1.2,3.2,v.z);
 float fl=.86+.14*sin(t*(7.+B.w*5.)+B.w*60.)*sin(t*3.1+B.w*20.);k=vec3(on*f*near,fl,sz*uP.y/max(v.z,.1));vr=B.y;hz=1.-exp(-max(v.z-20.,0.)*.0052);if(on*f*near<.003)gl_Position=vec4(9.,9.,0.,1.);else gl_Position=clip(v);}`,
  Ie =
    Kt +
    `in vec2 l;in vec3 k;flat in float vr;in float hz;uniform sampler2D uTx;uniform float uCol,uAsp;
void main(){vec2 u=l+.5;vec4 x=vec4(0.);if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec2 q=vec2((vr+clamp(u.x,.004,.996))/uCol,1.-u.y);x=texture(uTx,q);}vec3 c=lin(x.rgb)*k.y*1.12;c=mix(c,vec3(.55,.16,.035),hz*.45);
 float r=length(vec2(l.x*uAsp,l.y+.10));float hal=exp(-r*r*7.5)*.34+exp(-r*3.4)*.20;hal*=smoothstep(1.24,.55,max(abs(l.x),abs(l.y)))*k.y;vec3 g=vec3(1.,.40,.10)*hal*mix(1.,.55,hz);float a=x.a*k.x;float e=smoothstep(.40,.98,T)*.4+.6;o=vec4((out3(c)*x.a+pow(g*e,vec3(.75))*(1.-x.a)*.72)*k.x,a);}`;
function we(e, t, c) {
  let { gl: r } = e,
    F = r.canvas,
    I = 0.9,
    D = 1.6,
    k = 0.579,
    C = 2357,
    G = 2215,
    R = c ? [0.15386782, 0.8780974, 0.0234763, 1] : [0, 1, 0, 1],
    T = (R[1] - R[0]) * C,
    h = (R[3] - R[2]) * G,
    N = I * C,
    S = e.program("layout(location=0)in vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}", ze),
    d = e.program(Fe, Pe),
    P = e.program(_e, Se),
    v = e.program(Be, Ce),
    x = e.program(Ne, Ie),
    b = c ? e.grid(110, 110) : e.grid(190, 150),
    a = e.target(),
    n = { ready: !1, wish: null },
    o = {},
    s = c ? 170 : 330,
    f = [],
    l = 5,
    i = () => (l = (l * 16807) % 2147483647) / 2147483647;
  for (let u = 0; u < s; u++) {
    let p = u < s * 0.72,
      g = p ? 66 + Math.pow(i(), 1.5) * 300 : 8 + Math.pow(i(), 0.75) * 44,
      _ = g * (p ? 0.6 : 0.64) + 1,
      A = i() * 2 - 1;
    p || (A = Math.sign(A) * Math.pow(Math.abs(A), 0.55));
    let O = A * _ + (p ? g * 0.1 : 0);
    f.push([O, g, 0.55 + i() * 0.75, i(), 1.05 + i() * 0.5 + (p ? 0.35 : 0), Math.floor(i() * 4), 0.5 + i() * 0.36, i()]);
  }
  f.sort((u, p) => p[1] - u[1]);
  let y = f.filter((u) => u[1] > 60).length,
    B = e.inst(new Float32Array(f.slice(0, y).flat()), [4, 4]),
    E = e.inst(new Float32Array(f.slice(y).flat()), [4, 4]),
    L = e.inst(new Float32Array([0, 10, 1, 0.5, 1, 0, 0, 0.5]), [4, 4]);
  return (
    (n.load = async () => {
      let u = t + "media/c/home-",
        p = c ? "m" : "",
        g = !window.EWPACK && !c && innerWidth * Math.min(devicePixelRatio || 1, 1.6) > 1500,
        _ = await Promise.all(
          [
            e.pic(u + (c ? "nmf" : g ? "nf" : "nf2")),
            e.pic(u + (c ? "ms" : "s")),
            e.pic(u + (c ? "mb" : "b")),
            e.image(u + "g.webp"),
            e.image(t + "media/c/lanterns.webp"),
          ].concat(["day", "sunset", "night"].map((A) => e.pic(t + `media/c/name-${A}${c ? "-m" : ""}`))),
        );
      ((o = {
        land: e.tex(_[0], { aniso: 4 }),
        sky: e.tex(_[1]),
        boat: e.tex(_[2]),
        geo: e.tex(_[3], { mip: !1 }),
        lan: e.tex(_[4], { aniso: 2 }),
        n: n.noise || (n.noise = e.noise()),
      }),
        ["day", "sunset", "night"].forEach((A, O) => (o[A] = e.tex(_[5 + O], { aniso: 4 }))),
        (n.ready = !0));
    }),
    (n.wishTex = (u) => {
      (o.wish && e.drop(o.wish), (o.wish = e.tex(u)));
    }),
    (n.geom = (u, p) => {
      let g = Math.max(u / T, p / h),
        _ = n.anchor === undefined ? (c ? 0.5 : 0.36) : n.anchor,
        A = (u - T * g) / 2,
        O = (p - h * g) * _;
      return { s: g, P: [(2 * g * N) / u, (2 * g * N) / p, (2 * (A + (0.5 - R[0]) * C * g)) / u - 1, 1 - (2 * (O + (k - R[2]) * G * g)) / p] };
    }),
    (n.draw = (u) => {
      if (!n.ready) return;
      let { T: p, t: g, W: _, H: A } = u,
        O = n.geom(_, A).P,
        H = u.pitch || 0,
        lt = [u.mx * 0.9, D + (u.my || 0) * 0.25 + (u.up || 0), u.z || 0],
        Mt = [Math.cos(H), Math.sin(H)],
        wt = w(0.02, 0.5, p),
        K = Y(-0.1, 0.1165, Math.pow(wt, 0.7)),
        it = Y(0.52, -0.035, wt),
        j = he([K, it, 1]),
        Q = he([(c ? 0.545 : 0.455 - 0.5) / I + (c ? -0.5 / I : 0), ((k - (c ? 0.2 : 0.225)) * G) / N + w(0.45, 0.9, p) * 0.035, 1]),
        yt = w(0.52, 0.8, p),
        ft = [];
      for (let tt = 0; tt < 5; tt++) {
        let at = (g * 0.5 + tt * 7.7) % 34,
          V = Math.sin(Math.PI * U(at / 34));
        ft.push(
          [-22, 14, -9, 25, 3][tt] + Math.sin(g * 0.21 + tt * 2) * 1.5,
          at + 1,
          [44, 47, 60, 52, 38][tt],
          yt * V * (0.95 + 0.1 * Math.sin(g * 6 + tt * 9)),
        );
      }
      let pt = {
          uP: O,
          uC: lt,
          uA: Mt,
          uM: 1,
          T: p,
          t: g,
          uSun: j,
          uMoon: Q,
          uN: o.n,
          uI: [N / C, N / G, k],
          uI2: [N / C, N / G, k, D],
          uS: [R[0], R[2], 1 / (R[1] - R[0]), 1 / (R[3] - R[2])],
          uX: R,
          uG: o.geo,
          uQ: ft.flat(),
          uK: o.sky,
          uPx: 2 / (O[1] * A),
          uMs: [u.mx, u.my],
          uAsp: 0.8,
          uOne: [0, 0, 0, 0],
          uOn: 1,
          uCol: 4,
        },
        vt = 58,
        et = (2 / O[0]) * vt,
        nt = c ? 0.035 : 0.105,
        Vt = c ? 0.965 : 0.895,
        gt = { fw: 55, fh: 21.7532, y0: -1.0924, wid: 50, top: 19.1 },
        zt = Math.min((et * (Vt - nt)) / gt.wid, (((1 - O[3] - ((c ? 150 : 190) / A) * 2 + 0) / O[1]) * vt) / gt.top + D / gt.top),
        rt = ((nt + Vt - 1 - O[2]) / O[0]) * vt,
        Rt = (-(1 - u.rise) * 21.2 - (u.sink || 0) * 22) * zt;
      n.name = { k: zt, cx: rt };
      let bt = (tt, at) => {
        e.to(at);
        let V = { ...pt, uM: tt };
        (tt < 0 && r.colorMask(!0, !0, !0, !1),
          e.use(S, V),
          e.draw(e.full),
          p > 0.5 && (e.use(x, { ...V, uTx: o.lan }), e.draw(B, B.c)),
          tt > 0 && (e.use(P, { ...V, uR: a.t, uL: o.land, uV: [1 / F.width, 1 / F.height], uPh: 1 }), e.draw(e.quad)),
          e.use(d, { ...V, uFlat: 0, uL: o.land, uLim: 0.612, uCut: tt > 0 ? 0.6056 : 0.6053 }),
          e.draw(b),
          tt < 0 && r.colorMask(!0, !0, !0, !0),
          u.bare ||
            (e.use(v, {
              ...V,
              uT0: o.day,
              uT1: o.sunset,
              uT2: o.night,
              uB: [rt, gt.y0 * zt, gt.fw * zt, gt.fh * zt],
              uZ: [vt, Rt],
              uSw: u.sweep === void 0 ? 999 : u.sweep,
            }),
            e.draw(e.quad)),
          e.use(d, { ...V, uFlat: 40, uL: o.boat, uLim: 0.64, uCut: 0 }),
          e.draw(b),
          p > 0.5 && (e.use(x, { ...V, uTx: o.lan }), e.draw(E, E.c)),
          u.wish && o.wish && (e.use(x, { ...V, uTx: o.wish, uCol: 1, uOne: u.wish, uOn: u.wishA }), e.draw(L, 1)));
      };
      (a.size(F.width * 0.5, F.height * 0.5),
        r.bindFramebuffer(r.FRAMEBUFFER, a.fb),
        r.clearColor(0, 0, 0, 0),
        r.clear(r.COLOR_BUFFER_BIT),
        bt(-1, a),
        r.activeTexture(r.TEXTURE15),
        r.bindTexture(r.TEXTURE_2D, a.t),
        r.generateMipmap(r.TEXTURE_2D),
        bt(1, u.out || null));
    }),
    n
  );
}
var he = (e) => {
  let t = Math.hypot(...e);
  return e.map((c) => c / t);
};
var ht = Math.PI / 180,
  De = `in vec2 v;uniform vec3 uE;uniform vec4 uO;uniform vec3 uL;uniform vec2 uR;uniform float t,uAl;uniform sampler2D uD,uC,uG,uN;out vec4 o;
#define lin(c) pow(c,vec3(2.2))
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float sat(float x){return clamp(x,0.,1.);}
vec3 stars(vec2 q){vec3 s=vec3(0.);for(int i=0;i<3;i++){float k=i==0?26.:i==1?48.:84.;vec2 c=q*k+float(i)*19.7,ic=floor(c),f=fract(c)-.5;float r=h1(ic),r2=h1(ic+7.7);vec2 of=vec2(h1(ic+3.1),h1(ic+9.2))*.7-.35;float d=length(f-of)/k*uR.y;float m=pow(r,i==0?16.:i==1?18.:14.);s+=exp(-pow(d/(.50+m*.75),2.))*m*(.75+.25*sin(t*(1.+r2*2.)+r2*40.))*mix(vec3(.62,.80,1.),vec3(1.,.86,.66),r2)*(i==0?1.7:1.1);}return s;}
void main(){vec2 px=(v*.5+.5)*uR;vec2 p=(px-uE.xy)/uE.z;float r=length(p);vec2 sq=(px-uR*.5)/uR.y+uO.zw*.10;vec3 c=stars(sq);float band=exp(-pow((sq.y*.8+sq.x*.42-.12)/.20,2.));c+=band*vec3(.012,.020,.032)*smoothstep(.25,.9,texture(uN,sq*.55).r);
 float rim=sat(dot(normalize(vec3(p,.30)),uL)*.5+.5);
 if(r>1.-3./uE.z){float d=max(0.,(r-1.)*uE.z/uR.y);float g=exp(-d*26.)*.55+exp(-d*7.)*.16;c=c*(1.-exp(-d*9.)*.0)+mix(vec3(.02,.10,.26),vec3(.30,.62,1.),pow(rim,2.2))*g*(.22+2.4*pow(rim,4.));c+=vec3(1.,.55,.25)*pow(rim,18.)*(exp(-d*10.)*.9);}
 float a=1.-smoothstep(1.-1.4/uE.z,1.,r);
 if(a>0.){float z=sqrt(max(0.,1.-r*r));vec3 n=vec3(p,z);float ca=cos(uO.x),sa=sin(uO.x);vec3 q=vec3(n.x,n.y*ca+n.z*sa,-n.y*sa+n.z*ca);float la=asin(clamp(q.y,-1.,1.)),lo=atan(q.x,q.z)+uO.y;vec2 u=vec2(lo/6.2831853+.5,.5-la/3.14159265);vec2 dx=dFdx(u),dy=dFdy(u);dx.x=dx.x-floor(dx.x+.5);dy.x=dy.x-floor(dy.x+.5);
  vec3 day=lin(textureGrad(uD,u,dx,dy).rgb);float li=textureGrad(uG,u,dx,dy).r,cl=textureGrad(uC,u+vec2(t*.00010,0.),dx,dy).r,cs=textureGrad(uC,u+vec2(t*.00010+.0016,.0010),dx,dy).r;
  float l=dot(n,uL),k=smoothstep(-.10,.26,l),tw=exp(-pow(l/.11,2.));float sea=smoothstep(.0,.05,day.b-day.r*1.05);
  vec3 dc=day*1.55*(.10+1.05*sat(l))*(1.-cs*.45);vec3 hv=normalize(uL+vec3(0.,0.,1.));dc+=vec3(.9,.78,.55)*pow(sat(dot(n,hv)),60.)*sea*.55;dc=mix(dc,vec3(.92,.95,1.)*(.06+1.05*sat(l)),cl*.86);
  vec3 nc=day*vec3(.012,.026,.055)*1.2+vec3(.0012,.0035,.009)+cl*vec3(.006,.012,.022);float lt=li*(1.-cl*.55);nc+=vec3(1.,.46,.12)*pow(lt,1.1)*1.5+vec3(1.,.78,.42)*pow(lt,3.)*2.4;
  vec3 e=mix(nc,dc,k);e+=vec3(1.,.36,.12)*tw*(.10+cl*.55)*.42;float f=pow(1.-z,3.);e+=mix(vec3(.010,.045,.11),vec3(.30,.60,1.),pow(rim,2.))*f*(.35+1.5*pow(rim,3.));c=mix(c,e,a);}
 c=max(c,0.);vec3 kk=max(c-.72,0.);c=min(c,vec3(.72))+.28*(1.-exp(-kk/.28));c=pow(c,vec3(1./2.2));c+=(h1(gl_FragCoord.xy*.013+fract(t))-.5)*.006;o=vec4(c*uAl,uAl);}`,
  Oe = "layout(location=0)in vec2 a;layout(location=1)in vec3 b;uniform vec2 uR;out vec3 k;void main(){k=b;gl_Position=vec4(a/uR*2.-1.,0.,1.);}",
  Ue =
    "in vec3 k;uniform float uAl;out vec4 o;void main(){float d=abs(k.x),core=smoothstep(.20,.06,d),gl=exp(-d*d*9.);vec3 c=mix(vec3(1.,.55,.18),vec3(1.,.93,.72),core)*(core+gl*.55);float a=k.y*uAl;o=vec4(c*a,core*a*.9);}",
  le = [32, 34.87],
  me = [13.69, 100.75],
  ye = ([e, t]) => [Math.cos(e * ht) * Math.cos(t * ht), Math.cos(e * ht) * Math.sin(t * ht), Math.sin(e * ht)],
  Xe = (e, t, c = 0.1, r = 72) => {
    let F = ye(e),
      I = ye(t),
      D = Math.acos(U(F[0] * I[0] + F[1] * I[1] + F[2] * I[2], -1, 1)),
      k = [];
    for (let C = 0; C <= r; C++) {
      let G = C / r,
        R = Math.sin((1 - G) * D) / Math.sin(D),
        T = Math.sin(G * D) / Math.sin(D),
        h = F[0] * R + I[0] * T,
        N = F[1] * R + I[1] * T,
        S = F[2] * R + I[2] * T;
      k.push([Math.asin(S) / ht, Math.atan2(N, h) / ht, 1 + Math.sin(Math.PI * G) * c]);
    }
    return k;
  };
function ge(e, t, c) {
  let { gl: r } = e,
    F = { ready: !1 },
    I = e.program("layout(location=0)in vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}", De),
    D = e.program(Oe, Ue),
    k,
    C = Xe(le, me),
    G = r.createBuffer(),
    R = r.createVertexArray();
  return (
    r.bindVertexArray(R),
    r.bindBuffer(r.ARRAY_BUFFER, G),
    r.enableVertexAttribArray(0),
    r.vertexAttribPointer(0, 2, r.FLOAT, !1, 20, 0),
    r.enableVertexAttribArray(1),
    r.vertexAttribPointer(1, 3, r.FLOAT, !1, 20, 8),
    r.bindVertexArray(null),
    (F.load = async () => {
      let T = c ? "s" : "l",
        h = await Promise.all(["day", "lights", "clouds"].map((N) => e.image(`${t}w/g/${N}-${T}.webp`)));
      ((k = { d: e.tex(h[0], { rs: !0, aniso: 8 }), g: e.tex(h[1], { rs: !0, aniso: 8 }), c: e.tex(h[2], { rs: !0, aniso: 4 }) }), (F.ready = !0));
    }),
    (F.pt = (T, h, N, S = 1) => {
      let d = h * ht,
        P = (N - T.lon) * ht,
        v = Math.cos(d) * Math.sin(P),
        x = Math.sin(d),
        b = Math.cos(d) * Math.cos(P),
        a = T.lat * ht,
        n = x * Math.cos(a) - b * Math.sin(a),
        o = x * Math.sin(a) + b * Math.cos(a);
      return [T.cx + v * T.r * S, T.cy - n * T.r * S, o, (v * v + n * n) * S * S];
    }),
    (F.draw = (T) => {
      if (!F.ready) return;
      let { W: h, H: N, t: S, g: d } = T,
        P = e.gl.canvas.width / h;
      e.to(T.out || null);
      let v = (d.sun - d.lon) * ht,
        x = 4 * ht,
        b = [Math.cos(x) * Math.sin(v), Math.sin(x), Math.cos(x) * Math.cos(v)],
        a = d.lat * ht,
        n = [b[0], b[1] * Math.cos(a) - b[2] * Math.sin(a), b[1] * Math.sin(a) + b[2] * Math.cos(a)];
      (e.use(I, {
        uE: [d.cx * P, (N - d.cy) * P, d.r * P],
        uO: [a, d.lon * ht, T.mx || 0, (T.my || 0) + (d.sky || 0)],
        uL: n,
        uR: [h * P, N * P],
        t: S,
        uAl: T.a === void 0 ? 1 : T.a,
        uD: k.d,
        uG: k.g,
        uC: k.c,
        uN: T.noise,
      }),
        e.draw(e.full));
      let o = T.paths || [{ pts: C, f: T.fly }];
      for (let s of o) {
        let f = s.pts.length - 1,
          l = U(s.f) * f,
          i = [];
        for (let E = 0; E <= Math.ceil(l); E++) {
          let L = Math.min(E, l),
            u = Math.min(f - 1, Math.floor(L)),
            p = L - u,
            g = s.pts[u],
            _ = s.pts[u + 1],
            A = F.pt(d, g[0] + (_[0] - g[0]) * p, g[1] + (_[1] - g[1]) * p, g[2] + (_[2] - g[2]) * p);
          i.push([A[0], N - A[1], A[2] > 0 || A[3] > 1 ? 1 : 0, L / f]);
        }
        if (i.length < 2) continue;
        let y = s.w || 11,
          B = [];
        (i.forEach((E, L) => {
          let u = i[Math.max(0, L - 1)],
            p = i[Math.min(i.length - 1, L + 1)],
            g = p[0] - u[0],
            _ = p[1] - u[1],
            A = Math.hypot(g, _) || 1,
            O = (-_ / A) * y,
            H = (g / A) * y,
            lt = E[2] * (s.al || 1) * Y(0.35, 1, E[3] / Math.max(0.01, U(s.f)));
          B.push(E[0] + O, E[1] + H, 1, lt, E[3], E[0] - O, E[1] - H, -1, lt, E[3]);
        }),
          r.bindVertexArray(R),
          r.bindBuffer(r.ARRAY_BUFFER, G),
          r.bufferData(r.ARRAY_BUFFER, new Float32Array(B), r.DYNAMIC_DRAW),
          e.use(D, { uR: [h, N], uAl: T.a === void 0 ? 1 : T.a }),
          r.drawArrays(r.TRIANGLE_STRIP, 0, B.length / 5));
      }
      return C;
    }),
    (F.route = C),
    F
  );
}
var fe = `uniform float t;uniform sampler2D uN;
#define lin(c) pow(c,vec3(2.2))
vec3 out3(vec3 c){c=max(c,0.);vec3 k=max(c-.72,0.);c=min(c,vec3(.72))+.28*(1.-exp(-k/.28));return pow(c,vec3(1./2.2));}
float sat(float x){return clamp(x,0.,1.);}`,
  be = "uniform vec4 uP;uniform vec3 uC;vec4 clip(vec3 w){vec3 v=w-uC;return vec4(uP.x*v.x+uP.z*v.z,uP.y*v.y+uP.w*v.z,0.,v.z);}",
  Ge =
    "layout(location=0)in vec2 a;uniform vec4 uP,uX;uniform vec3 uI;uniform vec2 uOff;out vec2 u,p;void main(){vec2 q=vec2((a.x-uP.z)/uP.x,(a.y-uP.w)/uP.y);p=vec2(.5+q.x*uI.x,uI.z-q.y*uI.y);u=(p-uX.xz)/(uX.yw-uX.xz)+uOff;gl_Position=vec4(a,0.,1.);}",
  Ve =
    fe +
    "in vec2 u,p;uniform sampler2D uS;uniform vec3 uFog;uniform float uF,uEx;out vec4 o;void main(){vec2 q=vec2(abs(u.x),abs(u.y));q=min(q,2.-q);vec3 c=lin(texture(uS,clamp(q,.002,.998)).rgb)*uEx;c=mix(c,uFog,uF);o=vec4(out3(c),1.);}",
  We =
    be +
    "layout(location=0)in vec2 a;uniform vec4 uX;uniform vec3 uI;uniform sampler2D uG;out vec2 u,pp;out float z;void main(){pp=vec2(mix(uX.x,uX.y,a.x),mix(uX.z,uX.w,a.y));u=a;float d=textureLod(uG,pp,0.).r;z=1./(.0125+.205*d*d*.55+.205*d*.45);vec3 w=vec3((pp.x-.5)/uI.x*z,(uI.z-pp.y)/uI.y*z,z);gl_Position=clip(w);}",
  Ye =
    fe +
    `in vec2 u,pp;in float z;uniform sampler2D uL,uW;uniform vec3 uFog;uniform float uF,uEx,uWa;out vec4 o;void main(){vec2 s=u;float m=0.;if(uWa>.5){m=texture(uW,u).r;if(m>.02){float dp=sat(7./z);vec2 q=vec2(u.x*mix(60.,14.,dp),u.y*mix(300.,44.,dp));vec2 n=vec2(texture(uN,q*.06+vec2(t*.013,t*.02)).r,texture(uN,q*.09-vec2(t*.017,t*.011)).a)-.5;s+=n*vec2(.006,.010)*mix(.25,1.4,dp)*m;if(texture(uL,s).a<.9)s=u;}}
 vec4 c=texture(uL,s);if(c.a<.004)discard;vec3 l=lin(c.rgb)*uEx;if(m>.02){vec2 wp=(texture(uN,u*vec2(1.7,3.9)+.31).gb-.5)*1.7+(texture(uN,u*vec2(5.3,9.1)+.77).gb-.5)*.9;float g=texture(uN,mat2(.829,.559,-.559,.829)*vec2(u.x*11.3,u.y*39.)+wp+vec2(t*.05,-t*.07)).r*texture(uN,mat2(.682,-.731,.731,.682)*vec2(u.x*17.9,u.y*57.)-wp.yx*1.3-vec2(t*.06,t*.04)).a;float pt=smoothstep(.36,.66,texture(uN,u*vec2(1.3,3.1)+vec2(t*.009,.13)).r);l+=smoothstep(.47,.74,g)*dot(l,vec3(.33))*.95*m*(.18+.82*pt);}
 float f=sat(uF*(1.05+.0*z)+ (1.-exp(-z*uF*.10)));l=mix(l,uFog,f);o=vec4(out3(l)*c.a,c.a);}`,
  $e =
    be +
    "layout(location=0)in vec2 a;uniform vec4 uB;uniform float uZ;out vec2 u;void main(){u=vec2(a.x,1.-a.y);gl_Position=clip(vec3(uB.x+a.x*uB.z,uB.y+a.y*uB.w,uZ));}",
  qe =
    fe +
    "in vec2 u;uniform sampler2D uT;uniform vec3 uFog,uTn;uniform float uF,uSw;uniform vec4 uB;out vec4 o;void main(){vec4 x=texture(uT,u);if(x.a<.004)discard;vec3 c=lin(x.rgb)*uTn;float L=dot(c,vec3(.3,.6,.1));vec2 w=vec2(uB.x+u.x*uB.z,uB.y+(1.-u.y)*uB.w);float s=(w.x*.86+w.y*.42)-uSw;c+=vec3(1.7,1.35,.78)*(exp(-s*s*.02)*.35+exp(-s*s*.25)*.5)*L;c=mix(c,uFog,sat(uF*1.25));o=vec4(out3(c)*x.a,x.a);}",
  Qe = {
    "\u05E6\u05F3\u05D9\u05D0\u05E0\u05D2": 1,
    מאי: 2,
    בנגקוק: 3,
    פאטאיה: 4,
    הואה: 5,
    הין: 6,
    קו: 7,
    פאנגאן: 8,
    סמוי: 9,
    קאו: 10,
    לאק: 11,
    פוקט: 12,
    קרבי: 13,
    פי: 14,
    פריז: 15,
    רומא: 16,
    ברצלונה: 17,
    לונדון: 18,
    פראג: 19,
    סקי: 20,
    טיולים: 21,
    ירח: 22,
    דבש: 23,
    עם: 24,
    ילדים: 25,
    אירופה: 26,
    כמה: 27,
    עולה: 28,
    אופס: 29,
  };
function Te(e, t, c, r, F, I) {
  let { gl: D } = e,
    k = D.canvas,
    C = e.program(Ge, Ve),
    G = e.program(We, Ye),
    R = e.program($e, qe),
    T = c ? e.grid(80, 90) : e.grid(150, 110),
    h = { keys: I, st: {}, words: {} },
    N = 0.9,
    S = e.tex(null, { data: new Uint8Array([0, 0, 0, 0]), w: 1, h: 1, mip: !1 }),
    d = async (v) => {
      if (h.words[v]) return h.words[v];
      let x = Qe[v];
      return ((h.words[v] = e.pic(`${t}media/c/w${x}${c ? "-m" : ""}`).then((b) => ({ ...e.tex(b, { aniso: 4 }), m: F[x] }))), h.words[v]);
    };
  ((h.want = (v) => {
    let x = I[v];
    if (!x || h.st[x]) return;
    let b = (h.st[x] = { ready: !1 }),
      a = r[x],
      n = `${t}media/c/${x}-`,
      o = c ? "m" : "",
      s = !window.EWPACK && !c && innerWidth * Math.min(devicePixelRatio || 1, 1.5) > 1500;
    Promise.all([
      e.pic(n + (c ? "mf" : s ? "f" : "f2")),
      e.pic(n + (c ? "ms" : "s")),
      e.image(n + "d.webp"),
      a.w ? e.image(n + (c ? "mw" : "w") + ".webp") : null,
      ...a.t.map(d),
    ])
      .then(([f, l, i, y, ...B]) => {
        h.st[x] === b &&
          (b.jobs = [
            () => (b.l = e.tex(f, { aniso: 2 })),
            () => {
              ((b.s = e.tex(l)), (b.g = e.tex(i, { mip: !1 })), y && (b.w = e.tex(y, { mip: !1 })), (b.ws = B), (b.ready = !0));
            },
          ]);
      })
      .catch(() => {
        delete h.st[x];
      });
  }),
    (h.keep = (v) => {
      (h.want(v), h.want(v + 1), h.want(v - 1));
      for (let x in h.st) {
        let b = I.indexOf(x);
        if (Math.abs(b - v) > 2 && h.st[x].ready) {
          let a = h.st[x];
          ([a.l, a.s, a.g, a.w].forEach((n) => n && e.drop(n)), delete h.st[x]);
        }
      }
      for (let x in h.st) {
        let b = h.st[x];
        if (!b.ready && b.jobs && b.jobs.length) {
          b.jobs.shift()();
          break;
        }
      }
    }),
    (h.ready = (v) => {
      let x = h.st[I[v]];
      return x && x.ready;
    }));
  let P = (v, x, b) => {
    let a = r[v],
      n = c ? a.m : [0, 1, 0, 1],
      o = (n[1] - n[0]) * a.iw,
      s = (n[3] - n[2]) * a.ih,
      f = c ? a.mk : a.k,
      l = c ? a.mpy : a.py,
      i = Math.max((x * (c ? 1.02 : 1.042)) / o, (b * f * 1.012) / s),
      y = (x - o * i) * ((c && a.mox) || 0.5),
      B = b * (1 - f) + (b * f - s * i) * l,
      E = N * a.iw,
      L = 0.5;
    return {
      X: n,
      s: i,
      oy: B,
      ih: s,
      I: [E / a.iw, E / a.ih, L],
      P: [(2 * i * E) / x, (2 * i * E) / b, (2 * (y + (0.5 - n[0]) * a.iw * i)) / x - 1, 1 - (2 * (B + (L - n[2]) * a.ih * i)) / b],
    };
  };
  return (
    (h.draw = (v) => {
      let { i: x, s: b, t: a, W: n, H: o } = v,
        s = I[x],
        f = h.st[s];
      if ((e.to(v.out || null), !f || !f.ready)) return !1;
      let l = r[s],
        i = P(s, n, o),
        y = v.z,
        B = v.fog,
        E = [v.mx * 0.1 + v.dx, v.my * -0.05 + v.dy, y],
        L = {
          t: a,
          uN: v.noise,
          uP: i.P,
          uC: E,
          uX: i.X,
          uI: i.I,
          uFog: B,
          uF: v.f,
          uEx: v.ex || 1,
          uOff: [-E[0] * 0.012 + a * 35e-5, E[1] * 0.01 - y * 0.012],
        };
      (e.use(C, { ...L, uS: f.s }), e.draw(e.full));
      let u = 62,
        p = i.oy + (c ? l.mby : l.by) * i.ih * i.s,
        g = c ? l.mx0 : l.x0,
        _ = c ? l.mx1 : l.x1,
        A = c ? l.mln : 1,
        O = c ? l.madv : l.adv,
        H = c ? l.mcap : l.cap,
        lt = Math.min((n * (_ - g)) / O, (p - v.top) / (H + 0.8 * (A - 1))),
        Mt = (et) => (((et / n) * 2) / i.P[0]) * u,
        wt = Mt(lt),
        K = wt / 21.44,
        it = ((1 - (2 * p) / o - i.P[3]) / i.P[1]) * u,
        j = f.ws,
        Q = ((!c && l.gp) || 0.2) * wt,
        yt = A === 2 ? j.map((et) => [et]) : [j],
        ft = (et) =>
          yt.forEach((nt, Vt) => {
            let gt = nt.reduce((at, V) => at + V.m.wid * K, 0) + Q * (nt.length - 1),
              zt = c ? l.mta : "center",
              rt = ((g * 2 - 1 - i.P[2]) / i.P[0]) * u,
              Rt = ((_ * 2 - 1 - i.P[2]) / i.P[0]) * u,
              bt = zt === "start" ? Rt : (rt + Rt) / 2 + gt / 2,
              tt = it + (yt.length - 1 - Vt) * 0.8 * wt;
            for (let at of nt) {
              let V = at.m,
                Nt = V.wid * K,
                Dt = ((V.fw - V.wid) / 2) * K;
              if (((bt -= Nt), et && !et(j.indexOf(at)))) {
                bt -= Q;
                continue;
              }
              (e.use(R, {
                ...L,
                uB: [bt - Dt, tt + V.y0 * K, V.fw * K, V.fh * K],
                uZ: u,
                uT: at,
                uTn: v.tint || [1, 1, 1],
                uSw: v.sweep * n * 0 + Mt(v.sweep * n),
              }),
                e.draw(e.quad),
                (bt -= Q));
            }
          }),
        pt = c ? l.mfr : l.fr,
        vt = Array.isArray(pt);
      return (
        (!pt || vt) && ft(vt && ((et) => !pt.includes(et))),
        e.use(G, { ...L, uL: f.l, uG: f.g, uW: f.w || S, uWa: f.w ? 1 : 0 }),
        e.draw(T),
        pt && ft(vt && ((et) => pt.includes(et))),
        !0
      );
    }),
    h
  );
}
function He(e = 48) {
  let t = 1234567,
    c = () => (t = (t * 16807) % 2147483647) / 2147483647,
    r = (S) => {
      let d = new Float32Array(S * S * S);
      for (let P = 0; P < d.length; P++) d[P] = c();
      return d;
    },
    F = (S) => {
      let d = new Float32Array(S * S * S * 3);
      for (let P = 0; P < d.length; P++) d[P] = c();
      return d;
    },
    I = (S, d, P, v, x) => {
      ((P *= d), (v *= d), (x *= d));
      let b = P | 0,
        a = v | 0,
        n = x | 0,
        o = P - b,
        s = v - a,
        f = x - n;
      ((o = o * o * (3 - 2 * o)), (s = s * s * (3 - 2 * s)), (f = f * f * (3 - 2 * f)));
      let l = b % d,
        i = a % d,
        y = n % d,
        B = (l + 1) % d,
        E = (i + 1) % d,
        L = (y + 1) % d,
        u = (g, _, A) => S[(A * d + _) * d + g],
        p = (g, _, A) => g + (_ - g) * A;
      return p(p(p(u(l, i, y), u(B, i, y), o), p(u(l, E, y), u(B, E, y), o), s), p(p(u(l, i, L), u(B, i, L), o), p(u(l, E, L), u(B, E, L), o), s), f);
    },
    D = (S, d, P, v, x) => {
      ((P *= d), (v *= d), (x *= d));
      let b = P | 0,
        a = v | 0,
        n = x | 0,
        o = 9;
      for (let s = -1; s < 2; s++)
        for (let f = -1; f < 2; f++)
          for (let l = -1; l < 2; l++) {
            let i = (b + l + d) % d,
              y = (a + f + d) % d,
              B = (n + s + d) % d,
              E = ((B * d + y) * d + i) * 3,
              L = b + l + S[E] - P,
              u = a + f + S[E + 1] - v,
              p = n + s + S[E + 2] - x,
              g = L * L + u * u + p * p;
            g < o && (o = g);
          }
      return 1 - Math.min(1, Math.sqrt(o));
    },
    k = r(3),
    C = r(6),
    G = r(12),
    R = F(4),
    T = F(9),
    h = new Uint8Array(e * e * e * 2),
    N = 0;
  for (let S = 0; S < e; S++)
    for (let d = 0; d < e; d++)
      for (let P = 0; P < e; P++) {
        let v = P / e,
          x = d / e,
          b = S / e,
          a = I(k, 3, v, x, b) * 0.55 + I(C, 6, v, x, b) * 0.3 + I(G, 12, v, x, b) * 0.15,
          n = D(R, 4, v, x, b) * 0.68 + D(T, 9, v, x, b) * 0.32;
        ((h[N++] = U((a * 0.52 + n * 0.62 - 0.28) * 1.75) * 255), (h[N++] = n * 255));
      }
  return { o: h, N: e };
}
var je = `in vec2 v;uniform vec2 uR;uniform float uM,uZ,uT;uniform vec3 uA,uB,uS;uniform highp sampler3D uV;out vec4 o;
// thin at first and drawn out along the flight, then heavier and rounder
float den(vec3 p){vec3 k=mix(vec3(.060,.078,.026),vec3(.085,.115,.075),uM);float n=textureLod(uV,p*k,0.).r;n+=(textureLod(uV,p*k*3.1+vec3(.3,uT*.006,.1),0.).r-.5)*mix(.22,.34,uM);return n;}
float den2(vec3 p){return den(p)+(textureLod(uV,p*mix(vec3(.55,.7,.22),vec3(.9),uM),0.).g-.42)*mix(.10,.13,uM);}
void main(){vec2 p=v*vec2(uR.x/uR.y,1.);vec3 rd=normalize(vec3(p,1.25)),ro=vec3(2.7,1.3,uZ),L=normalize(uS);float cov=mix(.96,.25,uM),sf=mix(.62,.42,uM),a=0.,t=.35,mu=max(dot(rd,L),0.);vec3 c=vec3(0.);float g=pow(mu,6.)*.55+pow(mu,40.)*.6;float j=fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5453);t+=j*.10;
for(int i=0;i<25;i++){vec3 q=ro+rd*t;float n=den2(q),d=smoothstep(cov,cov+sf,n+mix(.16,.10,uM)*smoothstep(5.,0.,t));d*=smoothstep(.2,1.1,t);if(d>.004){float s=smoothstep(cov,cov+sf,den(q+L*.55)),s2=smoothstep(cov,cov+sf,textureLod(uV,(q+L*1.5)*mix(vec3(.060,.078,.026),vec3(.085,.115,.075),uM),0.).r);float li=exp(-(s*1.25+s2*.85+d*.30));vec3 k=mix(uB,uA,li)*(1.+g*(1.-d*.6))+uA*g*.25;float e=1.-exp(-d*(.34+t*.10)*2.1);c+=(1.-a)*e*k;a+=(1.-a)*e;if(a>.985)break;}t+=.29+t*.088;}
// far haze closes what is left when we are deep inside
float hz=smoothstep(.72,1.02,uM);c+=(1.-a)*hz*mix(uB,uA,.72+.28*mu);a+=(1.-a)*hz;vec3 q=c/max(a,.003);o=vec4(pow(clamp(1.-exp(-q*1.55),0.,1.),vec3(1./2.2))*a,a);}`,
  Ze =
    "in vec2 v;uniform sampler2D uT;uniform vec2 uP;uniform float uM;out vec4 o;void main(){vec2 u=v*.5+.5;vec4 c=vec4(0.);for(int i=0;i<4;i++)c+=texture(uT,u+(vec2(float(i&1),float(i>>1))-.5)*uP*1.1);c*=.25;float r=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);o=vec4(c.rgb+(r-.5)*.008*c.a,c.a);}";
function Ee(e, t) {
  let { gl: c } = e,
    r = "layout(location=0)in vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(a,0.,1.);}",
    F = e.program(r, je),
    I = e.program(r, Ze),
    D = e.target(),
    k = null,
    C = () => {
      let { o: R, N: T } = He(t ? 40 : 48),
        h = c.createTexture();
      (c.activeTexture(c.TEXTURE14),
        c.bindTexture(c.TEXTURE_3D, h),
        c.pixelStorei(c.UNPACK_ALIGNMENT, 1),
        c.pixelStorei(c.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !1),
        c.texImage3D(c.TEXTURE_3D, 0, c.RG8, T, T, T, 0, c.RG, c.UNSIGNED_BYTE, R),
        c.pixelStorei(c.UNPACK_ALIGNMENT, 4));
      for (let [N, S] of [
        [c.TEXTURE_WRAP_S, c.REPEAT],
        [c.TEXTURE_WRAP_T, c.REPEAT],
        [c.TEXTURE_WRAP_R, c.REPEAT],
        [c.TEXTURE_MIN_FILTER, c.LINEAR],
        [c.TEXTURE_MAG_FILTER, c.LINEAR],
      ])
        c.texParameteri(c.TEXTURE_3D, N, S);
      k = h;
    },
    G = {
      warm: () => {
        k || C();
      },
    };
  return (
    (G.draw = (R) => {
      if (R.m <= 0.002) return;
      k || C();
      let T = (N) => Math.round(N),
        h = t ? 3.2 : 3.6;
      (D.size(T(c.canvas.width / h), T(c.canvas.height / h)),
        e.to(D),
        c.clearColor(0, 0, 0, 0),
        c.clear(c.COLOR_BUFFER_BIT),
        c.disable(c.BLEND),
        c.activeTexture(c.TEXTURE14),
        c.bindTexture(c.TEXTURE_3D, k),
        e.use(F, { uR: [R.W, R.H], uM: Math.min(1.04, R.m), uZ: R.z, uT: R.t, uA: R.a, uB: R.b, uS: R.s || [0.42, 0.16, 0.9] }),
        F.u.uV && c.uniform1i(F.u.uV[0], 14),
        e.draw(e.full),
        c.enable(c.BLEND),
        e.to(R.out || null),
        e.use(I, { uT: D, uP: [1 / D.w, 1 / D.h], uM: R.m }),
        e.draw(e.full));
    }),
    G
  );
}
var Re = {
  "chiang-mai": {
    t: ["\u05E6\u05F3\u05D9\u05D0\u05E0\u05D2", "\u05DE\u05D0\u05D9"],
    iw: 2200,
    ih: 929,
    m: [0.4, 0.8, 0, 1],
    by: 0.37,
    py: 0,
    x0: 0.375,
    x1: 0.991,
    cap: 0.66,
    adv: 4.44,
    k: 1,
    mby: 0.4,
    mpy: 0,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 2.09,
    mln: 2,
    mk: 1,
    mta: "start",
    w: 0,
    bg: "#b8a69a",
    mox: 0.92,
    gp: 0.9,
    fr: [0],
  },
  bangkok: {
    t: ["\u05D1\u05E0\u05D2\u05E7\u05D5\u05E7"],
    iw: 2400,
    ih: 1600,
    m: [0.26, 0.8, 0, 1],
    by: 0.63,
    py: 0.62,
    x0: 0.055,
    x1: 0.995,
    cap: 0.66,
    adv: 2.24,
    k: 1,
    mby: 0.315,
    mpy: 0.6,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 2.24,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#4794c7",
  },
  pattaya: {
    t: ["\u05E4\u05D0\u05D8\u05D0\u05D9\u05D4"],
    iw: 2200,
    ih: 1467,
    m: [0.22, 0.78, 0, 1],
    by: 0.41,
    py: 0.16,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 2.65,
    k: 1,
    mby: 0.36,
    mpy: 0.2,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 2.65,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#6e7c90",
  },
  "hua-hin": {
    t: ["\u05D4\u05D5\u05D0\u05D4", "\u05D4\u05D9\u05DF"],
    iw: 2200,
    ih: 1702,
    m: [0.2, 0.8, 0, 1],
    by: 0.405,
    py: 0.12,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 2.88,
    k: 1,
    mby: 0.385,
    mpy: 0.1,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.68,
    mln: 2,
    mk: 0.86,
    mta: "center",
    w: 1,
    bg: "#d6dbe8",
  },
  "koh-phangan": {
    t: ["\u05E7\u05D5", "\u05E4\u05D0\u05E0\u05D2\u05D0\u05DF"],
    iw: 2200,
    ih: 1702,
    m: [0.36, 0.98, 0, 1],
    by: 0.335,
    py: 0.06,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 3.2,
    k: 1,
    mby: 0.325,
    mpy: 0.1,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 2.31,
    mln: 2,
    mk: 0.8,
    mta: "center",
    w: 1,
    bg: "#e5f0f8",
    fr: [0],
  },
  "koh-samui": {
    t: ["\u05E7\u05D5", "\u05E1\u05DE\u05D5\u05D9"],
    iw: 2200,
    ih: 1650,
    m: [0.12, 0.72, 0, 1],
    by: 0.42,
    py: 0.24,
    x0: 0.015,
    x1: 0.615,
    cap: 0.66,
    adv: 2.34,
    k: 1,
    mby: 0.44,
    mpy: 0.4,
    mx0: 0.05,
    mx1: 0.8,
    mcap: 0.66,
    madv: 1.45,
    mln: 2,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#4fa8d3",
    fr: [0],
  },
  "khao-lak": {
    t: ["\u05E7\u05D0\u05D5", "\u05DC\u05D0\u05E7"],
    iw: 2200,
    ih: 1650,
    m: [0.4, 1, 0, 1],
    by: 0.425,
    py: 0.28,
    x0: 0.02,
    x1: 0.925,
    cap: 0.8,
    adv: 2.69,
    k: 1,
    mby: 0.4,
    mpy: 0.3,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.8,
    madv: 1.33,
    mln: 2,
    mk: 0.9,
    mta: "center",
    w: 1,
    bg: "#4e8cbc",
    mfr: 1,
    fr: 1,
  },
  phuket: {
    t: ["\u05E4\u05D5\u05E7\u05D8"],
    iw: 2200,
    ih: 1467,
    m: [0.16, 0.69, 0, 1],
    by: 0.645,
    py: 0.62,
    x0: 0.36,
    x1: 0.99,
    cap: 0.66,
    adv: 1.64,
    k: 1,
    mby: 0.42,
    mpy: 0.7,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.64,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#5f90b7",
  },
  krabi: {
    t: ["\u05E7\u05E8\u05D1\u05D9"],
    iw: 2200,
    ih: 2750,
    m: [0.04, 0.96, 0.1, 1],
    by: 0.468,
    py: 0.3,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 1.58,
    k: 1,
    mby: 0.425,
    mpy: 0.35,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.58,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#65abd3",
  },
  "phi-phi": {
    t: ["\u05E4\u05D9", "\u05E4\u05D9"],
    iw: 2400,
    ih: 1824,
    m: [0.36, 0.94, 0, 1],
    by: 0.47,
    py: 0.12,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 1.66,
    k: 1,
    mby: 0.47,
    mpy: 0.1,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.66,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#e1b8af",
  },
  paris: {
    t: ["\u05E4\u05E8\u05D9\u05D6"],
    iw: 2400,
    ih: 1596,
    m: [0.36, 0.9, 0, 1],
    by: 0.715,
    py: 0.62,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 1.36,
    k: 1,
    mby: 0.525,
    mpy: 0.6,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.36,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#5d6888",
  },
  rome: {
    t: ["\u05E8\u05D5\u05DE\u05D0"],
    iw: 2400,
    ih: 1598,
    m: [0.36, 0.93, 0, 1],
    by: 0.475,
    py: 0.35,
    x0: 0.37,
    x1: 0.99,
    cap: 0.66,
    adv: 1.61,
    k: 1,
    mby: 0.47,
    mpy: 0.3,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.61,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#c3d6ed",
  },
  barcelona: {
    t: ["\u05D1\u05E8\u05E6\u05DC\u05D5\u05E0\u05D4"],
    iw: 2400,
    ih: 1917,
    m: [0.24, 0.8, 0, 1],
    by: 0.375,
    py: 0.05,
    x0: 0.015,
    x1: 0.985,
    cap: 0.8,
    adv: 2.74,
    k: 1,
    mby: 0.375,
    mpy: 0,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.8,
    madv: 2.74,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#c3cac7",
  },
  london: {
    t: ["\u05DC\u05D5\u05E0\u05D3\u05D5\u05DF"],
    iw: 2200,
    ih: 1466,
    m: [0.12, 0.68, 0, 1],
    by: 0.435,
    py: 0.24,
    x0: 0.565,
    x1: 0.985,
    cap: 0.8,
    adv: 1.84,
    k: 1,
    mby: 0.215,
    mpy: 0.3,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.8,
    madv: 1.84,
    mln: 1,
    mk: 0.82,
    mta: "center",
    w: 1,
    bg: "#9f88a9",
  },
  prague: {
    t: ["\u05E4\u05E8\u05D0\u05D2"],
    iw: 2400,
    ih: 1856,
    m: [0.2, 0.88, 0, 1],
    by: 0.46,
    py: 0.2,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 1.69,
    k: 1,
    mby: 0.43,
    mpy: 0.2,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.69,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#a47887",
    mfr: 1,
    fr: 1,
  },
  ski: {
    t: ["\u05E1\u05E7\u05D9"],
    iw: 2200,
    ih: 1467,
    m: [0.18, 0.76, 0, 1],
    by: 0.63,
    py: 0.4,
    x0: 0.6,
    x1: 0.985,
    cap: 0.66,
    adv: 1.18,
    k: 1,
    mby: 0.58,
    mpy: 0.4,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.18,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#244e91",
    mfr: 1,
  },
  honeymoon: {
    t: ["\u05D9\u05E8\u05D7", "\u05D3\u05D1\u05E9"],
    iw: 2200,
    ih: 1467,
    m: [0.22, 0.8, 0, 1],
    by: 0.52,
    py: 0.5,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 2.84,
    k: 1,
    mby: 0.475,
    mpy: 0.5,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.45,
    mln: 2,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#c67256",
  },
  tours: {
    t: ["\u05D8\u05D9\u05D5\u05DC\u05D9\u05DD"],
    iw: 2200,
    ih: 1626,
    m: [0.4, 0.98, 0, 1],
    by: 0.455,
    py: 0.1,
    x0: 0.015,
    x1: 0.985,
    cap: 0.8,
    adv: 2.1,
    k: 1,
    mby: 0.44,
    mpy: 0.1,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.8,
    madv: 2.1,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#7e92c4",
  },
  europe: {
    t: ["\u05D0\u05D9\u05E8\u05D5\u05E4\u05D4"],
    iw: 2400,
    ih: 1500,
    m: [0.235, 0.725, 0, 1],
    by: 0.565,
    py: 0.52,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 2.29,
    k: 1,
    mby: 0.5,
    mpy: 0.6,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 2.29,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#8a6b93",
    mfr: 1,
  },
  kids: {
    t: ["\u05E2\u05DD", "\u05D9\u05DC\u05D3\u05D9\u05DD"],
    iw: 1600,
    ih: 1280,
    m: [0.1, 0.86, 0, 1],
    by: 0.345,
    py: 0.24,
    x0: 0.015,
    x1: 0.985,
    cap: 0.8,
    adv: 2.94,
    k: 1,
    mby: 0.332,
    mpy: 0.5,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.8,
    madv: 2.94,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#6a675f",
  },
  cost: {
    t: ["\u05DB\u05DE\u05D4", "\u05E2\u05D5\u05DC\u05D4"],
    iw: 1600,
    ih: 1067,
    m: [0.36, 0.98, 0, 1],
    by: 0.62,
    py: 0.5,
    x0: 0.015,
    x1: 0.985,
    cap: 0.8,
    adv: 3.2,
    k: 1,
    mby: 0.6,
    mpy: 0.5,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.58,
    mln: 2,
    mk: 1,
    mta: "center",
    w: 0,
    bg: "#494239",
  },
  longtail: {
    t: ["\u05D0\u05D5\u05E4\u05E1"],
    iw: 2200,
    ih: 1509,
    m: [0.02, 0.6, 0, 1],
    by: 0.592,
    py: 0.42,
    x0: 0.015,
    x1: 0.985,
    cap: 0.66,
    adv: 1.75,
    k: 1,
    mby: 0.592,
    mpy: 0.8,
    mx0: 0.05,
    mx1: 0.95,
    mcap: 0.66,
    madv: 1.75,
    mln: 1,
    mk: 1,
    mta: "center",
    w: 1,
    bg: "#a0b8dd",
  },
};
var Le = {
  1: { fw: 44.4357, fh: 14.8582, y0: -0.9111, wid: 39.4357, em: 21.44 },
  2: { fw: 27.7945, fh: 14.1593, y0: -0.7115, wid: 22.7945, em: 21.44 },
  3: { fw: 46.719, fh: 19.4046, y0: -5.3891, wid: 41.719, em: 21.44 },
  4: { fw: 54.6139, fh: 15.2857, y0: -1.0333, wid: 49.6139, em: 21.44 },
  5: { fw: 35.8055, fh: 14.4957, y0: -0.8076, wid: 30.8055, em: 21.44 },
  6: { fw: 22.8796, fh: 18.4034, y0: -5.103, wid: 17.8796, em: 21.44 },
  7: { fw: 17.4422, fh: 18.175, y0: -5.0378, wid: 12.4422, em: 21.44 },
  8: { fw: 48.4025, fh: 19.4753, y0: -5.4093, wid: 43.4025, em: 21.44 },
  9: { fw: 31.8774, fh: 14.3114, y0: -0.7411, wid: 26.8774, em: 21.44 },
  10: { fw: 26.5174, fh: 18.5562, y0: -5.1467, wid: 21.5174, em: 21.44 },
  11: { fw: 29.5554, fh: 22.9602, y0: -5.1831, wid: 24.5554, em: 21.44 },
  12: { fw: 35.3991, fh: 18.9292, y0: -5.2532, wid: 30.3991, em: 21.44 },
  13: { fw: 34.2768, fh: 18.8821, y0: -5.2398, wid: 29.2768, em: 21.44 },
  14: { fw: 17.9066, fh: 13.5505, y0: -0.3993, wid: 12.9066, em: 21.44 },
  15: { fw: 29.9424, fh: 14.1914, y0: -0.6792, wid: 24.9424, em: 21.44 },
  16: { fw: 35.0702, fh: 14.4648, y0: -0.7988, wid: 30.0702, em: 21.44 },
  17: { fw: 57.0133, fh: 19.6048, y0: -1.0041, wid: 52.0133, em: 21.44 },
  18: { fw: 39.3853, fh: 23.373, y0: -5.3011, wid: 34.3853, em: 21.44 },
  19: { fw: 36.6762, fh: 14.5323, y0: -0.818, wid: 31.6762, em: 21.44 },
  20: { fw: 26.6722, fh: 18.5627, y0: -5.1485, wid: 21.6722, em: 21.44 },
  21: { fw: 44.6292, fh: 19.0847, y0: -0.8554, wid: 39.6292, em: 21.44 },
  22: { fw: 26.6335, fh: 14.0525, y0: -0.6395, wid: 21.6335, em: 21.44 },
  23: { fw: 32.516, fh: 14.2995, y0: -0.7101, wid: 27.516, em: 21.44 },
  24: { fw: 22.0066, fh: 15.3674, y0: -2.0933, wid: 17.0066, em: 21.44 },
  25: { fw: 38.8048, fh: 18.8401, y0: -0.7856, wid: 33.8048, em: 21.44 },
  26: { fw: 48.6927, fh: 15.037, y0: -0.9622, wid: 43.6927, em: 21.44 },
  27: { fw: 31.2388, fh: 14.2459, y0: -0.6947, wid: 26.2388, em: 21.44 },
  28: { fw: 34.4681, fh: 20.1672, y0: -2.2428, wid: 29.4681, em: 21.44 },
  29: { fw: 35.5926, fh: 14.4868, y0: -0.805, wid: 30.5926, em: 21.44 },
};
export { U as clamp, Y as mix, w as ease, de as kit, we as lagoon, ge as globe, le as TLV, me as BKK, Te as places, Ee as clouds, Re as layout, Le as words, Qe as wordId };
