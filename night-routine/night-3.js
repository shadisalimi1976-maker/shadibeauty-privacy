'use strict';
{
const $ = id => document.getElementById(id), root = document.documentElement;
const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wide = () => innerWidth > 820;

/* ---------- products and packages (prices in toman, shop list 3 Dey 1405) ---------- */
const P = {
  cleanser: { fa: 'فوم', name: 'Isov Complex AC Bubble Cleanser', size: '۱۵۰ میل', price: 10700000, h: 84, w: 408, H: 1500, how: 'روی پوست خیس، دایره‌ای ماساژ بده و با آب ولرم بشور.', mix: 'عصاره سنتلا، روغن برگ درخت چای، پانتنول، آلانتوئین', pump: '۲ تا ۳ پمپ برای کل صورت کافی است.' },
  tea: { fa: 'شوینده', name: 'Derma Factory Tea Tree 59% Cleanser', size: '۱۵۰ میل', price: 4300000, h: 86, w: 367, H: 1323, how: 'مقدار کمی روی پوست خیس، دایره‌ای ماساژ بده و با آب ولرم بشور.', mix: '۵۹٪ عصاره درخت چای، ۱٪ پانتنول و ۰٫۵٪ سالیسیلیک اسید', pump: 'مقدار کمی برای کل صورت کافی است.', sal: 'شوینده' },
  toner: { fa: 'تونر', name: 'Isov Skin Hydration TC Toner', size: '۲۰۰ میل', price: 10700000, h: 100, w: 368, H: 1500, how: '۱ تا ۲ پمپ، صبح و شب، روی پوست تمیز.', mix: 'نیاسینامید، سدیم هیالورونات، آلانتوئین و کمی سالیسیلیک اسید', skin: 'مخصوصاً پوست چرب، مختلط و مستعد جوش', sal: 'تونر' },
  cica: { fa: 'تونر سیکا', name: 'Derma Factory Cica 90% Water Essence', size: '۱۵۰ میل', price: 4300000, h: 78, w: 430, H: 1273, how: 'بعد از شستن با کف دست ضربه‌های آرام بزن. اگر پوستت خیلی خشک است، چند لایه نازک بزن.', mix: '۹۰٪ عصاره سیکا (سنتلا) و مادکاسوساید', skin: 'پوست حساس و زبر' },
  retinal: { fa: 'رتینال', name: 'Celimax Retinal Shot Tightening Booster', size: '۱۵ میل', price: 7200000, h: 74, w: 321, H: 1500 },
  cream: { fa: 'کرم', name: 'Isov Centella TC Cream', size: '۳۰ میل', price: 7500000, h: 66, w: 433, H: 1471, last: 'کرم سنتلا', how: 'به اندازه لازم بردار و آرام ماساژ بده تا جذب شود.', mix: 'سنتلا، پانتنول، نیاسینامید، سدیم هیالورونات و کمی سالیسیلیک اسید', sal: 'کرم' },
  panth: { fa: 'سرا-پانتنول', name: 'Derma Factory Cera-Panthenol 11% Intensive Ampoule', size: '۳۰ میل', price: 3800000, h: 68, w: 291, H: 1324, last: 'آمپول سرا-پانتنول', how: 'با دست تمیز، آرام روی پوست پخش کن.', mix: '۱۰٪ پانتنول و ۱٪ سرامید. عطر دارد.' }
};
const PACK = { vip: { fa: 'VIP', items: ['cleanser', 'toner', 'retinal', 'cream'] }, eco: { fa: 'اقتصادی', items: ['tea', 'cica', 'retinal', 'cream'] } };
let pack = 'vip', swap = false; const off = new Set();
const money = n => String(n).replace(/\B(?=(\d{3})+$)/g, '٬').replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const set = () => PACK[pack].items.map(k => k === 'cream' && swap ? 'panth' : k);
const total = ks => ks.reduce((s, k) => s + P[k].price, 0);
const pic = (k, lazy) => `<img src="img/${k}.webp" width="${P[k].w}" height="${P[k].H}" alt="${P[k].name}"${lazy ? ' loading="lazy"' : ''}>`;
const HREF = ['#cleanse', '#tone', '#retinal', '#cream'];
function put(sec, k) {
  const s = document.querySelector(sec), p = P[k], im = s.querySelector('.prod');
  if (!im.src.endsWith(`/${k}.webp`)) { im.width = p.w; im.height = p.H; im.src = `img/${k}.webp`; im.alt = p.name; }
  for (const d of s.querySelectorAll('[data-f]')) {
    const f = d.dataset.f; if (f === 'name') d.innerHTML = `<bdi>${p.name}</bdi>، ${p.size}`; else d.textContent = f === 'price' ? money(p.price) + ' تومان' : p[f];
  }
}
function drawPack() {
  const ks = set();
  $('shelf').innerHTML = ks.map((k, i) => `<a class="it" href="${HREF[i]}" style="height:${P[k].h}%;--m:url(img/${k}.webp)"><i></i>${pic(k)}<span class="cost">${money(P[k].price)}<small>تومان</small></span></a>`).join('');
  put('.cleanse', ks[0]); put('.tone', ks[1]); put('.cream-s', ks[3]);
  $('limePrice').textContent = money(P.retinal.price); $('lastName').textContent = P[ks[3]].last;
  const s = ks.map(k => P[k].sal).filter(Boolean); $('sal').textContent = s.join(' و ') + ' این روتین'; $('sal').nextSibling.textContent = s.length > 1 ? ' کمی سالیسیلیک اسید دارند و کنار رتینال ممکن است پوستت را خشک یا تحریک کنند. آهسته‌تر شروع کن یا از پزشک پوستت بپرس.' : ' کمی سالیسیلیک اسید دارد و کنار رتینال ممکن است پوستت را خشک یا تحریک کند. آهسته‌تر شروع کن یا از پزشک پوستت بپرس.';
  document.querySelector('.alt').hidden = pack !== 'eco';
  $('altSay').textContent = swap ? 'الان آمپول سرا-پانتنول جای کرم سنتلا نشسته است.' : 'اگر کرم سنتلا الان در بودجه‌ات نیست، آمپول سرا-پانتنول درما فکتوری را جایش بگذار.';
  $('alt').textContent = swap ? `برگرداندن کرم سنتلا، ${money(P.cream.price)}` : `سرا-پانتنول، ${money(P.panth.price)} تومان`;
  document.querySelectorAll('.sw button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === pack));
  document.querySelectorAll('.packs').forEach(e => { if (!e.children.length) e.innerHTML = Object.keys(PACK).map(p => `<button data-p="${p}"><b>پکیج ${PACK[p].fa}</b><span></span></button>`).join('');
    for (const b of e.children) { const p = b.dataset.p; b.setAttribute('aria-pressed', p === pack); b.lastChild.textContent = money(total(p === pack ? ks : PACK[p].items)) + ' تومان'; } });
}
function choose(p, s) { pack = p; swap = p === 'eco' && s; drawPack(); order(); washAgain(); scenes.forEach(x => { x.made = false; x.size(); }); }
document.addEventListener('click', e => { const b = e.target.closest('.packs button, .sw button'); if (b && b.dataset.p !== pack) { off.clear(); choose(b.dataset.p, false); } });
$('alt').onclick = () => choose('eco', !swap);

/* ---------- one lamp for the whole page ---------- */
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

let light = -.56; const scenes = [];
function setLight(v) { light = v; root.style.setProperty('--L', v.toFixed(3)); scenes.forEach(s => s.wake()); }
$('lamp').oninput = e => setLight(e.target.value / 50 - 1);
let hand = 0;
$('lamp').addEventListener('pointerdown', () => hand = Date.now());
document.querySelector('.hero').addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse' || e.target.id === 'lamp') return;
  hand = Date.now(); const v = e.clientX / innerWidth; $('lamp').value = v * 100; setLight(v * 2 - 1);
});
/* the lamp strolls by itself until someone grabs it */
let ph = Math.asin((light + .12) / .7);
setInterval(() => {
  if (still || document.hidden || Date.now() - hand < 9000) return;
  ph += .055; const v = Math.sin(ph) * .7 - .12;
  $('lamp').value = (v + 1) * 50; setLight(v);
}, 120);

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
  sc=vec3(0.,.42,.42);sa=sh*.42;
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
#ifdef LIME
  c=mix(vec3(.80,.86,.30),vec3(.955,.985,.66),smoothstep(-.45,.8,df))+pow(sp,34.)*.22;
#endif
  vec4 o=vec4(sc*sa,sa);o=vec4(c*a,a)+o*(1.-a);gl_FragColor=o;}`;

drawPack();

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
  const a = box(s, document.querySelector('.hero .it:first-child img')), c = box(s, document.querySelector('.hero .it:last-child img')), k = Math.min(a.w, .15) * (wide() ? .78 : .62), up = k * .12;
  return [
    ...mound(a.x + a.w - k, a.y + a.h - up, k, [[.92, .0, .17], [1.12, -.06, .2], [1.34, .03, .14], [1.02, .1, .13], [.76, .07, .1], [.0, .04, .13], [-.16, -.02, .16]]),
    ...mound(c.x + c.w * 1.0, c.y + c.h - up, k, [[.0, -.03, .17], [.24, -.08, .23], [.5, .0, .17], [.7, .06, .1], [.3, .09, .14]])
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
const pumpFoam = (s, i, now) => { const b = box(s, document.querySelector('.cleanse .prod')); b.x += b.w / 2 - b.h * .136; b.w = b.h * .272; return FOAM[i].map(([x, y, r], j) => ({ x: b.x + b.w * (.5 + x), y: b.y + b.h + b.w * (y - .04), r: now ? r * b.w : 0, to: r * b.w, at: performance.now() + (now ? 0 : j * 60) })); };
const foam = new Liquid('foam', 'FOAM', s => FOAM.slice(0, pumps + 1).flatMap((_, i) => pumpFoam(s, i, true)));
$('pump').onclick = () => {
  sfx(pumps === 3 ? 'pour' : 'foam', .5);
  if (pumps === 3) { pumps = 0; foam.b.forEach((b, i) => { if (i >= FOAM[0].length) { b.to = 0; b.at = 0; } }); setTimeout(() => { if (!pumps) foam.b.length = FOAM[0].length; }, 700); }
  else { foam.b.length = Math.min(foam.b.length, FOAM.slice(0, pumps + 1).flat().length); pumps++; if (foam.made) foam.b.push(...pumpFoam(foam, pumps, false)); }
  foam.wake(1500);
  pumpSay();
};
function pumpSay() {
  $('pumpSay').textContent = [P[set()[0]].pump, 'یکی. از گونه‌ها شروع کن و دور چشم نبر.', 'دو تا. برای بیشتر شب‌ها همین کافی است.', 'سه تا. دیگر نه؛ حالا ماساژ بده و بشور.'][pumps];
  $('pump').textContent = pumps === 3 ? 'بشور و از اول' : 'پمپ بزن';
}
function washAgain() { pumps = 0; pumpSay(); }

/* toner: pat the drops until the skin drinks them */
const drops = new Liquid('drops', 'GEL', s => {
  const b = box(s, document.querySelector('.tone .prod')), k = wide() ? b.h : b.h * 1.0;
  const m = wide() ? [[-.17, .17, .135], [.19, .74, .24], [-.34, .87, .065], [.42, .1, .07], [-.13, 1.01, .05]] : [[-.02, .1, .15], [.12, .86, .175], [-.12, .62, .07], [.25, -.035, .035], [-.09, 1.01, .05]];
  const old = s.b; return m.map(([x, y, r], i) => { const R = old[i] && old[i].to === 0 ? 0 : r * k; return { x: b.x + b.w * .5 + x * k, y: b.y + y * b.h, r: R, to: R, full: r * k }; });
});
function pat(i) {
  if (i >= 0) sfx('plink', .45);
  if (i < 0) { drops.b.forEach(b => b.to = b.full); say(); drops.wake(1500); return; }
  const b = drops.b[i]; b.v = b.r * .09; b.to = 0; drops.wake(1500); say();
}
function say() {
  const left = drops.b.filter(b => b.to > 0).length;
  $('patSay').textContent = left === drops.b.length ? 'یا روی خود قطره‌ها بزن.' : left ? `${fa(left)} قطره مانده؛ آرام ادامه بده.` : 'نشست. حالا چند لحظه صبر کن تا پوستت خشک شود.';
  $('pat').textContent = left ? 'ضربه بزن' : 'یک بار دیگر';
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
/* the tube travels with the cream: tip on the stroke while it moves, then home */
const tubeBox = document.querySelector('.tube'), tube = tubeBox.firstElementChild, T = { x: 0, y: 0, r: -13, s: 1, raf: 0, tip: null };
function tubeStep() {
  let g = { x: 0, y: 0, r: -13, s: 1 };
  if (T.tip) {
    const c = cream.cv.getBoundingClientRect(), b = tubeBox.getBoundingClientRect();
    g = { x: c.left + T.tip.x * c.height - (b.left + b.width / 2), y: c.top + T.tip.y * c.height - b.bottom, s: .62 }; g.r = Math.max(-46, Math.min(34, -14 + (g.x - T.x) * .22));
  }
  const e = T.tip ? .3 : .09; let d = 0;
  for (const k in g) { const m = g[k] - T[k]; T[k] += m * e; d += Math.abs(m); }
  tube.style.transform = `translate(${T.x.toFixed(1)}px,${T.y.toFixed(1)}px) rotate(${T.r.toFixed(2)}deg) scale(${T.s.toFixed(3)})`;
  T.raf = T.tip || d > .3 ? requestAnimationFrame(tubeStep) : 0;
}
const follow = p => { T.tip = p; if (!T.raf && !still) T.raf = requestAnimationFrame(tubeStep); };
let show = 0;
function replay() {
  cancelAnimationFrame(show); if (still || !cream.made) { cream.b = first(cream); cream.wake(); return; }
  const all = first(cream); let t0 = 0; cream.b = [];
  const run = t => { t0 = t0 || t; const q = Math.min((t - t0 - 450) / 1900, 1), n = Math.max(0, Math.ceil((q * q * (3 - 2 * q)) * all.length)); follow(all[Math.max(0, n - 1)]); if (q > 0) { cream.b = all.slice(0, n); cream.wake(); } if (q < 1) show = requestAnimationFrame(run); else follow(null); };
  show = requestAnimationFrame(run);
}
let shown = false;
const so = new IntersectionObserver(x => { if (x[0].isIntersecting && !shown) { shown = true; replay(); } }, { threshold: .6 }); so.observe(tubeBox);
$('spread').addEventListener('pointerdown', e => { if (e.button) return; stroke = true; cancelAnimationFrame(show); shown = true; cream.b = []; $('spread').setPointerCapture(e.pointerId); draw(e); });
$('spread').addEventListener('pointermove', e => stroke && draw(e));
for (const t of ['pointerup', 'pointercancel']) $('spread').addEventListener(t, () => { if (!stroke) return; stroke = false; follow(null); if (cream.b.length < 4) { cream.b = first(cream); cream.wake(); } });
let smT = 0;
function draw(e) {
  if (Date.now() - smT > 650) { smT = Date.now(); sfx('smear', .3); }
  const r = $('spread').getBoundingClientRect(), x = (e.clientX - r.left) / r.height, y = (e.clientY - r.top) / r.height, b = cream.b, l = b[b.length - 1], z = wide() ? .085 : cream.w * .10;
  if (l && Math.hypot(l.x - x, l.y - y) < z * .3) return;
  const q = l ? { x: l.x + (x - l.x) * .7, y: l.y + (y - l.y) * .7 } : { x, y };
  b.push({ ...q, r: z }); if (b.length > N) b.shift();
  follow(q); b.forEach((p, i) => p.r = z * (.42 + .62 * (1 - i / b.length) ** .7)); cream.wake();
}
$('again').onclick = () => { sfx('smear', .35); replay(); };

/* celimax: squeeze a dab out of the nozzle */
let squeezes = 0;
const limeTube = document.querySelector('.stage .prod');
const smear = s => { const p = []; for (let i = 0; i < 20; i++) { const t = i / 19; p.push({ x: s.w * (.27 + .47 * t + .03 * Math.sin(t * 3)), y: .60 - .40 * t * t - .05 * t, r: .105 * (1 - t) ** .75 * Math.min(1, .8 + t * 2) + .006 }); } p.push({ x: 0, y: 0, r: 0 }); return p; };
const DAB = [[[0, .012, .017], [-.012, .03, .021], [.012, .04, .021], [.0, .05, .015]], Array.from({ length: 14 }, (_, i) => { const t = i / 13, w = t * 9.5, R = .05 * (1 - t * .85); return [Math.cos(w + 2.6) * R, .058 + Math.sin(w + 2.6) * R * .5 - t * .02, .027 - .008 * t]; })];
const dab = (s, i, now) => { const c = s.cv.getBoundingClientRect(), x = (limeTube.offsetLeft + limeTube.offsetWidth / 2) / c.height, y = (limeTube.offsetTop + limeTube.offsetHeight) / c.height; return DAB[i].map(([a, b, r], j) => ({ x: x + a, y: y + b, r: now ? r : 0, to: r, at: performance.now() + (now ? 0 : 90 + j * 55) })); };
const lime = new Liquid('lime', 'CREAM\n#define LIME', s => [...smear(s), ...DAB.slice(0, squeezes).flatMap((_, i) => dab(s, i, true))]);
$('squeeze').onclick = () => {
  sfx(squeezes === 2 ? 'smear' : 'squeeze', .5);
  if (squeezes === 2) { squeezes = 0; lime.b = smear(lime); }
  else { lime.b.push(...dab(lime, squeezes, false)); squeezes++; if (!still) limeTube.animate([{ transform: 'none' }, { transform: 'scale(.9,1.012)' }, { transform: 'none' }], { duration: 520, easing: 'ease-out' }); }
  lime.wake(1600);
  $('squeezeSay').textContent = ['یک فشار کوچک کافی است.', 'همین. حدود ۲ میلی‌متر برای شروع بس است.', 'این دیگر زیاد است؛ برای شروع همان یک فشار کوچک.'][squeezes];
  $('squeeze').textContent = squeezes === 2 ? 'پاک کن' : 'فشار بده';
};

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

/* ---------- order: one button into the Instagram DM ---------- */
function order() {
  const ks = set(), show = pack === 'eco' ? [...ks.slice(0, 3), 'cream', 'panth'] : ks;
  const live = k => ks.includes(k) && !off.has(ks.indexOf(k)), l = ks.filter(live);
  $('pick').style.setProperty('--n', show.length);
  $('pick').innerHTML = show.map(k => `<button data-k="${k}" aria-pressed="${live(k)}" aria-label="${P[k].fa}، ${P[k].name}، ${money(P[k].price)} تومان"><span class="tick">${P[k].fa}<small>${money(P[k].price)}</small></span><span class="it" style="--h:calc(clamp(270px,46vw,470px)*${P[k].h * .0082});--m:url(img/${k}.webp)"><i></i>${pic(k, true)}</span></button>`).join('');
  const full = l.length === 4, alt = ks[3] === 'panth';
  const word = !l.length ? '' : full ? (pack === 'vip' ? 'VIP' : alt ? 'اقتصادی با سرا-پانتنول' : 'اقتصادی') : l.map(k => P[k].fa + (k === 'cleanser' || k === 'tea' || k === 'toner' ? (pack === 'vip' ? ' آیزو' : ' درما') : '')).join('، ');
  $('msg').textContent = l.length ? `${l.map(k => `${P[k].fa}: ${money(P[k].price)}`).join('\n')}\nجمع: ${money(total(l))} تومان` : 'هنوز محصولی انتخاب نکرده‌ای.';
  $('word').textContent = word; document.querySelector('.say').hidden = $('send').hidden = !l.length;
  /* ref lets a ManyChat "Instagram Ref URL" trigger answer by itself */
  $('send').href = 'https://ig.me/m/shadibeautyy?ref=' + (!full ? 'custom' : pack === 'vip' ? 'vip' : alt ? 'eco-panthenol' : 'eco');
}
$('pick').onclick = e => {
  const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k, i = set().indexOf(k);
  if (i < 0) { off.delete(3); choose('eco', !swap); } else { off.has(i) ? off.delete(i) : off.add(i); order(); }
  $('pick').querySelector(`[data-k="${k}"]`).focus({ preventScroll: true });
};
/* the word is also put on the clipboard, for people who do know how to paste */
$('send').onclick = () => { try { navigator.clipboard.writeText($('word').textContent).catch(() => {}); } catch {} };
order();
const mo = new ResizeObserver(([x]) => document.querySelector('.order').style.setProperty('--mh', x.target.offsetHeight + 'px')); mo.observe(document.querySelector('.msg'));

/* ---------- calm music: only after a tap, fades in and out ---------- */
const tune = $('calmMusic'), mus = $('music'); let want = false, fade = 0;
function level(to, done) { clearInterval(fade); fade = setInterval(() => { const d = to - tune.volume; if (Math.abs(d) < .03) { tune.volume = to; clearInterval(fade); if (done) done(); } else tune.volume += Math.sign(d) * .025; }, 40); }
async function music(on) {
  want = on; mus.setAttribute('aria-pressed', on);
  if (!on) return level(0, () => tune.pause());
  try { if (tune.paused) tune.volume = 0; await tune.play(); if (want) level(.55); } catch { want = false; mus.setAttribute('aria-pressed', false); }
}
mus.onclick = () => music(!want);
document.addEventListener('visibilitychange', () => { if (!want) return; if (document.hidden) { clearInterval(fade); tune.pause(); } else tune.play().then(() => level(.55), () => { want = false; mus.setAttribute('aria-pressed', false); }); });

/* ---------- nav highlight ---------- */
const links = [...document.querySelectorAll('nav a')];
const no = new IntersectionObserver(es => es.forEach(e => { const a = links.find(l => l.hash === '#' + e.target.id); if (a) a.classList.toggle('on', e.isIntersecting); }), { rootMargin: '-50% 0px -50% 0px' });
document.querySelectorAll('section[id]').forEach(s => no.observe(s));
}
