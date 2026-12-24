'use strict';
{
const $ = id => document.getElementById(id), root = document.documentElement;
const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wide = () => innerWidth > 820;

/* ---------- one lamp for the whole page ---------- */
let light = -.56; const scenes = [];
function setLight(v) { light = v; root.style.setProperty('--L', v.toFixed(3)); scenes.forEach(s => s.wake()); }
$('lamp').oninput = e => setLight(e.target.value / 50 - 1);
document.querySelector('.hero').addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse' || e.target.id === 'lamp') return;
  const v = e.clientX / innerWidth; $('lamp').value = v * 100; setLight(v * 2 - 1);
});

/* ---------- liquid: a small WebGL height field lit by the lamp ----------
   round kinds (foam, gel) are blobs [x, y, r]; cream is a stroke of points.
   Units: canvas height = 1, origin top-left. */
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
  for(int i=0;i<${N - 1};i++){if(i>=C-1)break;vec2 a=P[i].xy,b=P[i+1].xy,v=b-a,q=p-a;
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
  sc=vec3(0.,.42,.42);sa=sh*.42;
#endif
#ifdef CREAM
  sc=vec3(.05,.42,.35);sa=sh*.24;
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
  c=mix(vec3(.80,.945,.945),vec3(.90,.965,.97),smoothstep(0.,.8,df));
  c=mix(c,vec3(.42,.83,.81),pow(rim,1.6)*.75*(1.-back));
  c+=back*rim*vec3(.34,.30,.30);
  c+=smoothstep(.93,.975,sp)*.55;
  float m=cell(p*23.);c+=smoothstep(.10,.05,abs(m-.13))*.0;
  a*=.94;
#endif
#ifdef CREAM
  c=mix(vec3(.72,.88,.84),vec3(1.,1.,.99),smoothstep(-.35,.75,df))+pow(sp,40.)*.18;
#endif
  vec4 o=vec4(sc*sa,sa);o=vec4(c*a,a)+o*(1.-a);gl_FragColor=o;}`;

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
    this.b = this.layout(this); this.made = true; this.live = 0; this.wake();
  }
  /* sleeps when nothing moves, so an idle page costs nothing */
  wake(ms = 900) { this.live = Math.max(this.live, performance.now() + ms); if (!this.raf && this.seen && this.ok) this.raf = requestAnimationFrame(t => this.tick(t)); }
  tick(t) {
    this.raf = 0; if (!this.seen || !this.ok || !this.made) return;
    let moving = false;
    for (const b of this.b) if (b.to !== undefined) {
      if (b.at > t) { moving = true; continue; }
      b.v = ((b.v || 0) + (b.to - b.r) * .06) * .8; b.r = Math.max(0, b.r + b.v);
      if (still) { b.r = b.to; b.v = 0; }
      if (Math.abs(b.v) > 1e-5 || Math.abs(b.to - b.r) > 1e-4) moving = true;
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
/* element box in canvas units */
const box = (s, el) => { const c = s.cv.getBoundingClientRect(), r = el.getBoundingClientRect(); return { x: (r.left - c.left) / s.h, y: (r.top - c.top) / s.h, w: r.width / s.h, h: r.height / s.h }; };
const mound = (x, y, k, list) => list.map(([dx, dy, r]) => ({ x: x + dx * k, y: y + dy * k, r: r * k }));

/* hero: foam resting on the ledge between the bottles */
new Liquid('heroFoam', 'FOAM', s => {
  const a = box(s, document.querySelector('.hero .cleanser img')), c = box(s, document.querySelector('.hero .cream img')), k = a.w;
  return [
    ...mound(a.x + a.w * .02, a.y + a.h, k, [[.92, .0, .17], [1.12, -.06, .2], [1.34, .03, .14], [1.02, .1, .13], [.76, .07, .1], [.0, .04, .13], [-.16, -.02, .16]]),
    ...mound(c.x + c.w * 1.0, c.y + c.h, k, [[.0, -.03, .17], [.24, -.08, .23], [.5, .0, .17], [.7, .06, .1], [.3, .09, .14]])
  ];
});

/* cleanser: every pump piles more foam round the bottle */
let pumps = 0;
const FOAM = [
  [[-.62, .02, .2], [-.4, -.06, .23], [-.95, .06, .12], [.52, .02, .2], [.75, .07, .13]],
  [[-.78, -.14, .27], [-.42, -.34, .22], [.62, -.16, .27], [-.1, .06, .17], [-1.12, .02, .18], [.98, .02, .19], [-.72, .22, .15]],
  [[-.62, -.5, .24], [-1.02, -.24, .25], [.48, -.42, .22], [.92, -.2, .24], [.15, .06, .2], [-.36, .16, .19], [1.25, .05, .14], [.66, .2, .14]],
  [[-.5, -.84, .2], [-.86, -.66, .22], [.72, -.6, .25], [1.18, -.14, .22], [-1.36, -.02, .2], [-.76, .42, .13], [.4, -.76, .15], [-.33, .3, .11]]
];
const pumpFoam = (s, i, now) => { const b = box(s, document.querySelector('.cleanse .prod')); return FOAM[i].map(([x, y, r], j) => ({ x: b.x + b.w * (.5 + x), y: b.y + b.h + b.w * (y - .04), r: now ? r * b.w : 0, to: r * b.w, at: performance.now() + (now ? 0 : j * 60) })); };
const foam = new Liquid('foam', 'FOAM', s => FOAM.slice(0, pumps + 1).flatMap((_, i) => pumpFoam(s, i, true)));
$('pump').onclick = () => {
  if (pumps === 3) { pumps = 0; foam.b.forEach((b, i) => { if (i >= FOAM[0].length) { b.to = 0; b.at = 0; } }); setTimeout(() => { if (!pumps) foam.b.length = FOAM[0].length; }, 700); }
  else { foam.b.length = Math.min(foam.b.length, FOAM.slice(0, pumps + 1).flat().length); pumps++; if (foam.made) foam.b.push(...pumpFoam(foam, pumps, false)); }
  foam.wake(1500);
  $('pumpSay').textContent = ['۲ تا ۳ پمپ برای کل صورت کافی است.', 'یکی. از گونه‌ها شروع کن و دور چشم نبر.', 'دو تا. برای بیشتر شب‌ها همین کافی است.', 'سه تا. دیگر نه؛ حالا ماساژ بده و بشور.'][pumps];
  $('pump').textContent = pumps === 3 ? 'بشور و از اول' : 'پمپ بزن';
};

/* toner: pat the drops until the skin drinks them */
const drops = new Liquid('drops', 'GEL', s => {
  const b = box(s, document.querySelector('.tone .prod')), k = wide() ? b.h : b.h * 1.0;
  const m = wide() ? [[-.17, .17, .135], [.19, .74, .24], [-.34, .87, .065], [.42, .1, .07], [-.13, 1.01, .05]] : [[-.02, .1, .15], [.12, .86, .175], [-.12, .62, .07], [.3, .06, .06], [-.09, 1.01, .05]];
  const old = s.b; return m.map(([x, y, r], i) => { const R = old[i] && old[i].to === 0 ? 0 : r * k; return { x: b.x + b.w * .5 + x * k, y: b.y + y * b.h, r: R, to: R, full: r * k }; });
});
function pat(i) {
  if (i < 0) { drops.b.forEach(b => b.to = b.full); say(); drops.wake(1500); return; }
  const b = drops.b[i]; b.v = b.r * .09; b.to = 0; drops.wake(1500); say();
}
function say() {
  const left = drops.b.filter(b => b.to > 0).length;
  $('patSay').textContent = left === drops.b.length ? 'یا روی خود قطره‌ها بزن.' : left ? `${fa(left)} قطره مانده؛ آرام ادامه بده.` : 'نشست. حالا چند لحظه صبر کن تا پوستت خشک شود.';
  $('pat').textContent = left ? 'پَت بزن' : 'یک بار دیگر';
}
$('pat').onclick = () => drops.b.length && pat(drops.b.findIndex(b => b.to > 0));
$('drops').onclick = e => {
  const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.height, y = (e.clientY - r.top) / r.height;
  const i = drops.b.findIndex(b => b.to > 0 && Math.hypot(b.x - x, b.y - y) < b.r + .015); if (i >= 0) pat(i);
};

/* cream: draw a swipe with a finger */
const first = s => {
  const W = s.w, pts = [], wd = wide(), cx = wd ? W * .30 : W * .5, cy = wd ? .50 : 1 - .30 * Math.min(1.2 * W, 1), a = wd ? Math.min(W * .27, .44) : W * .42, z = wd ? .085 : W * .10;
  for (let i = 0; i < 30; i++) { const t = i / 29; pts.push({ x: cx - a + 2 * a * t, y: cy + (wd ? .27 : a * .75) * Math.sin(t * Math.PI * 1.9 + 2.5) * (1 - .25 * t), r: z * (1.12 - .72 * t * t) * Math.min(1, .75 + t * 3) }); }
  return pts;
};
const cream = new Liquid('spread', 'CREAM', first);
let stroke = false;
$('spread').addEventListener('pointerdown', e => { if (e.button) return; stroke = true; cream.b = []; $('spread').setPointerCapture(e.pointerId); draw(e); });
$('spread').addEventListener('pointermove', e => stroke && draw(e));
for (const t of ['pointerup', 'pointercancel']) $('spread').addEventListener(t, () => { stroke = false; if (cream.b.length < 4) { cream.b = first(cream); cream.wake(); } });
function draw(e) {
  const r = $('spread').getBoundingClientRect(), x = (e.clientX - r.left) / r.height, y = (e.clientY - r.top) / r.height, b = cream.b, l = b[b.length - 1], z = wide() ? .085 : cream.w * .10;
  if (l && Math.hypot(l.x - x, l.y - y) < z * .3) return;
  const q = l ? { x: l.x + (x - l.x) * .7, y: l.y + (y - l.y) * .7 } : { x, y };
  b.push({ ...q, r: z }); if (b.length > N) b.shift();
  b.forEach((p, i) => p.r = z * (.42 + .62 * (1 - i / b.length) ** .7)); cream.wake();
}
$('again').onclick = () => { cream.b = first(cream); cream.wake(); };

/* ---------- retinal planner: weeks 1-2 alternate nights, then nightly ---------- */
let night = 1, calm = false;
const on = n => n <= 14 || calm ? n % 2 === 1 : true;
$('nights').innerHTML = Array.from({ length: 28 }, (_, i) => `<button data-n="${i + 1}">${fa(i + 1)}</button>`).join('');
function plan() {
  for (const b of $('nights').children) { const n = +b.dataset.n; b.className = on(n) ? 'on' : ''; b.setAttribute('aria-pressed', n === night); b.setAttribute('aria-label', `شب ${fa(n)}، ${on(n) ? 'رتینال' : 'استراحت'}`); }
  $('calm').setAttribute('aria-pressed', calm);
  $('tnTitle').textContent = on(night) ? `شب ${fa(night)}: ${calm ? 'اول ببین پوستت آرام شده' : 'رتینال'}` : `شب ${fa(night)}: استراحت`;
  $('tnText').textContent = !on(night) ? 'فوم، تونر، کرم. امشب رتینال نزن تا پوستت آرام بماند.'
    : calm ? 'اگر هنوز می‌سوزد یا قرمز است، امشب رتینال نزن. وقتی پوستت کاملاً آرام شد، با مقدار کمتر و یک شب در میان دوباره شروع کن.'
    : night <= 14 ? 'فوم، تونر، رتینال به اندازه ۲ میلی‌متر، کرم. فردا صبح ضدآفتاب.'
    : 'اگر پوستت عادت کرده، از هفته سوم هر شب روی کل صورت. فردا صبح ضدآفتاب.';
}
$('nights').onclick = e => { const b = e.target.closest('button'); if (b) { night = +b.dataset.n; plan(); } };
$('calm').onclick = () => { calm = !calm; plan(); };
plan();

/* ---------- order message ---------- */
const items = [
  { k: 'cleanser', fa: 'فوم', name: 'Isov Complex AC Bubble Cleanser', h: 72, w: 408, H: 1500 },
  { k: 'toner', fa: 'تونر', name: 'Isov Skin Hydration TC Toner', h: 84, w: 368, H: 1500 },
  { k: 'retinal', fa: 'رتینال', name: 'Celimax Retinal Shot Tightening Booster', h: 64, w: 321, H: 1500 },
  { k: 'cream', fa: 'کرم', name: 'Isov Centella TC Cream', h: 57, w: 433, H: 1471 }];
const chosen = new Set(items.map(i => i.k));
$('pick').innerHTML = items.map(i => `<button data-k="${i.k}" aria-label="${i.fa}، ${i.name}"><span class="tick">${i.fa}</span><span class="it" style="--h:calc(clamp(270px,46vw,470px)*${i.h / 100});--m:url(img/${i.k}.webp)"><i></i><img src="img/${i.k}.webp" width="${i.w}" height="${i.H}" alt="" loading="lazy"></span></button>`).join('');
function order() {
  for (const b of $('pick').children) b.setAttribute('aria-pressed', chosen.has(b.dataset.k));
  const l = items.filter(i => chosen.has(i.k));
  $('msg').textContent = l.length ? `سلام شادی جان، قیمت و موجودی ${l.length === 4 ? 'کل روتین شب' : l.length === 1 ? 'این محصول' : 'این محصولات'} را می‌خواهم:\n${l.map(i => `${i.fa}: \u2066${i.name}\u2069`).join('\n')}` : 'هنوز محصولی انتخاب نکرده‌ای.';
  $('copy').disabled = !l.length; $('copy').style.opacity = l.length ? 1 : .5; $('copySay').textContent = '';
}
$('pick').onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k; chosen.has(k) ? chosen.delete(k) : chosen.add(k); order(); };
$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText($('msg').textContent); $('copySay').textContent = 'کپی شد. حالا اینستاگرام را باز کن و در دایرکت بچسبان.'; }
  catch { getSelection().selectAllChildren($('msg')); $('copySay').textContent = 'متن انتخاب شد؛ نگهش دار و کپی را بزن.'; }
};
order();
const mo = new ResizeObserver(([x]) => document.querySelector('.order').style.setProperty('--mh', x.target.offsetHeight + 'px')); mo.observe(document.querySelector('.msg'));

/* ---------- nav highlight ---------- */
const links = [...document.querySelectorAll('nav a')];
const no = new IntersectionObserver(es => es.forEach(e => { const a = links.find(l => l.hash === '#' + e.target.id); if (a) a.classList.toggle('on', e.isIntersecting); }), { rootMargin: '-50% 0px -50% 0px' });
document.querySelectorAll('section[id]').forEach(s => no.observe(s));
}
