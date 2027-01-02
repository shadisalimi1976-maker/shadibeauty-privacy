'use strict';
{
const $ = id => document.getElementById(id), root = document.documentElement;
const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const N = 40;
const FRAG = kind => `precision highp float;
#define ${kind}
uniform vec2 S; uniform vec3 P[${N}]; uniform float L; uniform int C;
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float cell(vec2 p){vec2 i=floor(p),f=fract(p);float d=1.;
  for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y);float h=hash(i+g);
    d=min(d,length(g+.5+.36*vec2(sin(h*40.),cos(h*70.))-f)/(.45+.75*h));}return d;}
#ifdef CREAM
float H(vec2 p){float d=9.,off=0.,w=.1;
  for(int i=0;i<${N - 1};i++){if(i>=C-1)break;if(min(P[i].z,P[i+1].z)<=.0005)continue;vec2 a=P[i].xy,b=P[i+1].xy,v=b-a,q=p-a;
    float t=clamp(dot(q,v)/max(dot(v,v),1e-6),0.,1.),r=mix(P[i].z,P[i+1].z,t),l=length(q-v*t)-r;
    if(l<d){d=l;w=r;off=(v.x*q.y-v.y*q.x)/max(length(v),1e-5);}}
  if(d>0.)return -d; float e=min(-d/w,1.);
  return w*(.42*pow(1.-pow(1.-e,2.6),.6)+.013*sin(off/w*17.)*smoothstep(0.,.4,e)+.05*sin(off/w*6.+1.)*e);}
#else
float H(vec2 p){float k=
#ifdef FOAM
  .03;
#else
  .012;
#endif
  float d=9.,R=.0,W=1e-5;
  for(int i=0;i<${N};i++){if(i>=C)break;vec3 b=P[i];if(b.z<.002)continue;float l=length(p-b.xy)-b.z;
    float h=clamp(.5+.5*(d-l)/k,0.,1.);d=mix(d,l,h)-k*h*(1.-h);
    float w=exp(-max(l,-b.z*.6)*26.);R+=b.z*w;W+=w;}
  R/=W; if(d>0.)return -d; float t=clamp(-d/R,0.,1.);
#ifdef FOAM
  return R*.95*sqrt(1.-(1.-t)*(1.-t));
#else
  return R*.34*pow(1.-pow(1.-t,3.),.5);
#endif
}
#endif
void main(){vec2 p=vec2(gl_FragCoord.x,S.y-gl_FragCoord.y)/S.y;float px=1./S.y;
  float h=H(p);vec2 l2=normalize(vec2(L*1.25,-.8));
  float sh=smoothstep(-.004,.014,H(p+l2*
#ifdef FOAM
  .05
#else
  .022
#endif
  ));
  vec3 sc=vec3(.0,.24,.2);float sa=sh*.34;
#ifdef GEL
  sc=vec3(.30,.07,.10);sa=sh*.40;
#endif
#ifdef CREAM
  sc=vec3(.05,.42,.35);sa=sh*.24;
#endif
#ifdef LIME
  sc=vec3(.35,.40,.18);sa=sh*.30;
#endif
  float a=smoothstep(-px*1.6,px*.6,h);
  float e=px*2.;vec3 n=normalize(vec3(max(h,0.)-max(H(p+vec2(e,0)),0.),max(h,0.)-max(H(p+vec2(0,e)),0.),e));
  vec3 l=normalize(vec3(l2,.75));float df=dot(n,l),sp=max(dot(reflect(-l,n),vec3(0,0,1)),0.);vec3 c;
#ifdef FOAM
  float b=cell(p*170.),b2=cell(p*64.+7.);
  float pit=smoothstep(.5,.1,b)*.03+smoothstep(.13,.05,abs(b2-.16))*.028*step(.72,hash(floor(p*21.)));
  c=mix(vec3(.47,.79,.72),vec3(1.),smoothstep(-.5,.86,df))-pit*vec3(1.1,.75,.8);
  c+=pow(sp,26.)*.12; c=mix(c,vec3(.62,.9,.83),pow(1.-n.z,3.)*.35);
#endif
#ifdef GEL
  float rim=1.-n.z, back=max(dot(n.xy,-l2),0.);
  c=mix(vec3(.84,.34,.33),vec3(.97,.64,.58),smoothstep(0.,.8,df));
  c=mix(c,vec3(.62,.10,.14),pow(rim,1.6)*.8*(1.-back));
  c+=back*rim*vec3(.42,.16,.14);
  c+=smoothstep(.93,.975,sp)*.55;
  float m=cell(p*23.);c+=smoothstep(.10,.05,abs(m-.13))*.0;
  a*=.94;
#endif
#ifdef CREAM
  c=mix(vec3(.72,.88,.84),vec3(1.,1.,.99),smoothstep(-.35,.75,df))+pow(sp,40.)*.18;
#endif
#ifdef LIME
  c=mix(vec3(.80,.86,.30),vec3(.955,.985,.66),smoothstep(-.45,.8,df))+pow(sp,34.)*.22;
#endif
  vec4 o=vec4(sc*sa,sa);o=vec4(c*a,a)+o*(1.-a);gl_FragColor=o;}`;


/* ---------- lamp ---------- */
/* ASMR: tiny sounds on the interactions, after the first tap */
let actx; const abufs = {};
async function sfx(n, v = .5) {
  try {
    actx ??= new (window.AudioContext || window.webkitAudioContext)();
    abufs[n] ??= fetch(`sfx/${n}.mp3`).then(r => r.arrayBuffer()).then(b => actx.decodeAudioData(b));
    const buf = await abufs[n];
    if (actx.state === 'suspended') await actx.resume();
    const s = actx.createBufferSource(), g = actx.createGain();
    g.gain.value = v; s.buffer = buf; s.connect(g); g.connect(actx.destination); s.start();
  } catch {}
}

let light = -.48; const scenes = [];
function setLight(v) { light = v; root.style.setProperty('--L', v.toFixed(3)); scenes.forEach(s => s.wake()); }
$('lamp').oninput = e => setLight(e.target.value / 50 - 1);
let hand = 0;
$('lamp').addEventListener('pointerdown', () => hand = Date.now());
document.querySelector('.hero').addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse' || e.target.id === 'lamp') return;
  hand = Date.now(); const v = e.clientX / innerWidth; $('lamp').value = v * 100; setLight(v * 2 - 1);
});
/* the lamp strolls by itself until someone grabs it */
let ph = Math.asin((light + .1) / .7);
setInterval(() => {
  if (still || document.hidden || Date.now() - hand < 9000) return;
  ph += .055; const v = Math.sin(ph) * .7 - .1;
  $('lamp').value = (v + 1) * 50; setLight(v);
}, 120);

/* ---------- liquid engine: blobs can grow (to) and fall (vy to ty) ---------- */
class Liquid {
  constructor(id, kind, layout) {
    this.cv = $(id); this.kind = kind; this.layout = layout; this.b = []; this.seen = false; this.live = 0;
    const gl = this.gl = this.cv.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
    if (!gl) return;
    this.init(); scenes.push(this);
    this.cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ok = false; });
    this.cv.addEventListener('webglcontextrestored', () => { this.init(); this.wake(); });
    const ro = new ResizeObserver(() => this.size()); ro.observe(this.cv);
    const io = new IntersectionObserver(x => { this.seen = x[0].isIntersecting; this.wake(); }, { rootMargin: '80px' }); io.observe(this.cv);
  }
  init() {
    const gl = this.gl, p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'], [gl.FRAGMENT_SHADER, FRAG(this.kind)]]) {
      const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
      if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o));
      gl.attachShader(p, o);
    }
    gl.linkProgram(p); gl.useProgram(p);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    this.u = Object.fromEntries(['S', 'P', 'L', 'C'].map(k => [k, gl.getUniformLocation(p, k)])); this.ok = true;
  }
  size() {
    const r = this.cv.getBoundingClientRect(), k = Math.min(devicePixelRatio || 1, 1.75, Math.sqrt(2.2e6 / (r.width * r.height || 1)));
    const w = Math.round(r.width * k), h = Math.round(r.height * k);
    if (!w || (w === this.cv.width && h === this.cv.height && this.made)) return;
    this.cv.width = w; this.cv.height = h; this.w = r.width / r.height; this.h = r.height;
    this.b = this.layout(this); this.made = true; this.wake();
  }
  wake(ms = 900) { this.live = Math.max(this.live, performance.now() + ms); if (!this.raf && this.seen && this.ok) this.raf = requestAnimationFrame(t => this.tick(t)); }
  tick(t) {
    this.raf = 0; if (!this.seen || !this.ok || !this.made) return;
    let moving = false;
    for (const b of this.b) {
      if (b.to !== undefined) {
        if (b.at > t) moving = true;
        else {
          b.v = ((b.v || 0) + (b.to - b.r) * .06) * .8; b.r = Math.max(0, b.r + b.v);
          if (still) { b.r = b.to; b.v = 0; }
          if (Math.abs(b.v) > 1e-5 || Math.abs(b.to - b.r) > 1e-4) moving = true;
        }
      }
      if (b.ty !== undefined) {
        b.vy = (b.vy || 0) + .0034; b.y += b.vy;
        if (still) { b.y = b.ty; }
        if (b.y >= b.ty) { b.y = b.ty; delete b.ty; delete b.vy; if (b.land) { b.land(); delete b.land; } }
        moving = true;
      }
    }
    this.lx = this.lx === undefined || still ? light : this.lx + (light - this.lx) * .14;
    if (Math.abs(this.lx - light) > .002) moving = true;
    const gl = this.gl, d = new Float32Array(N * 3), n = Math.min(this.b.length, N);
    for (let i = 0; i < n; i++) d.set([this.b[i].x, this.b[i].y, this.b[i].r], i * 3);
    gl.viewport(0, 0, this.cv.width, this.cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform2f(this.u.S, this.cv.width, this.cv.height); gl.uniform3fv(this.u.P, d); gl.uniform1f(this.u.L, this.lx); gl.uniform1i(this.u.C, n);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (moving || t < this.live) this.raf = requestAnimationFrame(q => this.tick(q));
  }
}
const box = (s, el) => { const c = s.cv.getBoundingClientRect(), r = el.getBoundingClientRect(); return { x: (r.left - c.left) / s.h, y: (r.top - c.top) / s.h, w: r.width / s.h, h: r.height / s.h }; };

/* hero: serum resting by the bottle */
new Liquid('pool', 'GEL', s => {
  const b = box(s, document.querySelector('#heroB img')), k = b.w;
  return [[.42, .05, .27], [-.14, .08, .2], [1.06, .03, .17], [1.32, .09, .1], [-.44, .1, .09], [.78, -.02, .15]]
    .map(([x, y, r]) => ({ x: b.x + b.w * x, y: b.y + b.h + k * (y - .03), r: r * k }))
    .concat([{ x: b.x - k * .9, y: b.y + b.h * .35, r: k * .07 }, { x: b.x + b.w + k * .75, y: b.y + b.h * .55, r: k * .05 }]);
});

/* real before/after: a drop of serum reveals the brand's 2-week photo */
const PAIRS = { neck: 'خط گردن', smile: 'خط خنده' };
const imA = $('ba-a'), imB = $('ba-b'), tagA = $('ba-tag');
let pair = 'neck', revealed = false, busy = false;
const splash = new Liquid('splash', 'GEL', () => []);
function setPair(p) {
  pair = p; revealed = false; busy = false;
  imB.src = `img/${p}-b.webp`; imA.src = `img/${p}-a.webp`;
  imA.style.transition = 'none'; imA.style.clipPath = 'circle(0px at 50% 42%)';
  tagA.style.opacity = 0; splash.b = []; splash.wake();
  document.querySelectorAll('.pf button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === p));
  say();
}
document.querySelector('.pf').onclick = e => { const b = e.target.closest('button'); if (b && b.dataset.p !== pair) setPair(b.dataset.p); };
$('drip').onclick = () => {
  if (busy) return;
  if (revealed) { setPair(pair === 'neck' ? 'smile' : 'neck'); return; }
  busy = true; sfx('pour', .4);
  const bead = $('bead'); bead.setAttribute('opacity', 1);
  if (!still) bead.animate([{ transform: 'translateY(0) scale(.3,.2)' }, { transform: 'translateY(6px) scale(1)' }], { duration: 420, easing: 'ease-in' });
  setTimeout(() => {
    bead.setAttribute('opacity', 0);
    const c = splash.cv.getBoundingClientRect(), br = document.querySelector('.ba').getBoundingClientRect();
    const px = .5, py = .42;
    const x = (br.left - c.left + br.width * px) / splash.h, ty = (br.top - c.top + br.height * py) / splash.h;
    const pipY = ($('pip').getBoundingClientRect().bottom - c.top) / splash.h;
    const drop = { x, y: pipY, r: .035, ty, land() {
      sfx('plink', .5); setTimeout(() => sfx('smear', .3), 500);
      drop.to = .055; drop.at = performance.now();
      for (const dx of [-.1, .1, -.18, .18]) splash.b.push({ x: x + dx, y: ty + .004, r: 0, to: .027 - Math.abs(dx) * .05, at: performance.now() + 40 });
      imA.style.transition = 'clip-path 1.5s cubic-bezier(.25,.6,.2,1)';
      requestAnimationFrame(() => imA.style.clipPath = `circle(135% at ${px * 100}% ${py * 100}%)`);
      tagA.style.opacity = 1;
      setTimeout(() => { splash.b.forEach(q => { q.to = 0; q.at = performance.now() + 300; }); revealed = true; busy = false; say(); splash.wake(1600); }, 900);
    } };
    splash.b.push(drop); splash.wake(2800);
  }, still ? 60 : 430);
};
function say() {
  $('dripSay').textContent = revealed
    ? 'همان ناحیه بعد از دو هفته، در تست خود برند. نتیجه در هر پوستی فرق دارد.'
    : `دکمه را بزن تا سرم روی ${PAIRS[pair]} بریزد.`;
  $('drip').textContent = revealed ? (pair === 'neck' ? 'حالا خط خنده' : 'حالا خط گردن') : 'بچکان';
}
setPair('neck');

/* brand-test bars fill when seen */
{
  const bo = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.querySelectorAll('.t i').forEach(i => i.style.width = i.dataset.w + '%'); bo.disconnect(); } }), { threshold: .4 });
  bo.observe(document.querySelector('.bars'));
}

/* calm music */
const tune = $('calmMusic'), mus = $('music'); let want = false, fade = 0;
function level(to, done) { clearInterval(fade); fade = setInterval(() => { const d = to - tune.volume; if (Math.abs(d) < .03) { tune.volume = to; clearInterval(fade); if (done) done(); } else tune.volume += Math.sign(d) * .025; }, 40); }
async function music(on) {
  want = on; mus.setAttribute('aria-pressed', on);
  if (!on) return level(0, () => tune.pause());
  try { if (tune.paused) tune.volume = 0; await tune.play(); if (want) level(.55); } catch { want = false; mus.setAttribute('aria-pressed', false); }
}
mus.onclick = () => music(!want);
document.addEventListener('visibilitychange', () => { if (!want) return; if (document.hidden) { clearInterval(fade); tune.pause(); } else tune.play().then(() => level(.55), () => { want = false; mus.setAttribute('aria-pressed', false); }); });

/* nav highlight */
const links = [...document.querySelectorAll('nav a')];
const no = new IntersectionObserver(es => es.forEach(e => { const a = links.find(l => l.hash === '#' + e.target.id); if (a) a.classList.toggle('on', e.isIntersecting); }), { rootMargin: '-50% 0px -50% 0px' });
document.querySelectorAll('section[id]').forEach(s => no.observe(s));
}
