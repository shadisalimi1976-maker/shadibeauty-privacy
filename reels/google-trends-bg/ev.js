const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const out = {};
  for (const scene of ['products', 'ingredients']) {
    await p.goto('about:blank'); await p.goto('file://' + __dirname + '/g.html#' + scene);
    out[scene] = await p.evaluate(() => {
      const ev = [], FPS = 240;
      const op = el => parseFloat(getComputedStyle(el).opacity) || 0;
      const watch = { pop: [...document.querySelectorAll('.ic, .it, .ic2, .badge')], whoosh: [document.getElementById('card'), document.getElementById('call'), ...(document.querySelectorAll('body > div[style*="border-radius:36px"]'))], chime: [...document.querySelectorAll('.glow')] };
      const cells = [...document.querySelectorAll('.cell')];
      let prevTxt = cells.map(c => c.textContent), prevOp = {}, lastChange = cells.map(() => -1);
      for (const k in watch) prevOp[k] = watch[k].map(op);
      for (let i = 1; i <= DUR * FPS; i++) {
        const t = i / FPS; render(t);
        cells.forEach((c, j) => { if (c.textContent !== prevTxt[j]) { ev.push(['tick', t]); prevTxt[j] = c.textContent; lastChange[j] = t; } else if (lastChange[j] > 0 && t - lastChange[j] > 0.15) { if (/[۱-۹]/.test(c.textContent)) ev.push(['land', lastChange[j]]); lastChange[j] = -1; } });
        for (const k in watch) watch[k].forEach((el, j) => { const o = op(el); if (prevOp[k][j] < 0.05 && o >= 0.05) ev.push([k, t]); prevOp[k][j] = o; });
      }
      ev.push(['title', 0]);
      return { dur: DUR, ev };
    });
  }
  require('fs').writeFileSync('events.json', JSON.stringify(out));
  await b.close();
})();
