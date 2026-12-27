// Checks every taskbar design on every screen edge in a browser (node tests/designs-test.js [filter]).
// For each: no script errors, the bar is on screen, every visible icon loaded, scroll arrows work when the
// apps don't fit, the window count shows, and the window previews open on screen with one picture per window.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ui = path.join(__dirname, '..', 'ui');
const app = fs.readFileSync(path.join(ui, 'app.js'), 'utf8');
const base = eval(app.match(/const DOCK_DESIGNS = (\[[\s\S]*?\]);/)[1]).map(d => d[0]);
const L = ['bar', 'pills', 'islands', 'floating', 'mac', 'neon', 'line', 'bubbles', 'slab', 'duo'];
const T = Object.keys(eval('(' + app.match(/const GEN_T = (\{[\s\S]*?\});/)[1] + ')'));
const all = [...new Set(['clear', 'mac', 'macos', 'macdark', 'mac3d', 'macglass', 'macclay', 'pills', 'pillslight', ...base, ...L.flatMap(l => (process.argv[3] === 'all' ? T : ['ocean', 'pearl', 'cyber']).map(t => `gen-${l}-${t}`))])]
  .filter(d => !process.argv[2] || d.includes(process.argv[2]));
const EDGES = { bottom: [1366, 300], top: [1366, 300], left: [380, 768], right: [380, 768] };
(async () => {
  let b = await chromium.launch(); const fails = [];
  const pages = {};
  for (const [e, [w, h]] of Object.entries(EDGES)) pages[e] = await b.newPage({ viewport: { width: w, height: h } });
  let n = 0;
  for (const d of all) for (const e of Object.keys(EDGES)) try {
    if (!b.isConnected()) { b = await chromium.launch(); for (const [k, [w, h]] of Object.entries(EDGES)) pages[k] = await b.newPage({ viewport: { width: w, height: h } }); }
    if (pages[e].isClosed()) pages[e] = await b.newPage({ viewport: { width: EDGES[e][0], height: EDGES[e][1] } });
    const p = pages[e], errs = [], onErr = x => errs.push(x.message); p.on('pageerror', onErr);
    const bad = m => fails.push(`${d} @${e}: ${m}`);
    await p.goto(`file://${ui}/dock.html?demo=${d}&a=35&s=40&e=${e}&n=24`);
    await p.evaluate(() => { pywebview.api.thumbs = h => Promise.resolve(Object.fromEntries(h.map(x => [x, 'img/logo-dock.png']))); });
    await p.waitForTimeout(d === 'drawer' ? 700 : 350);
    if (d === 'drawer') { await p.evaluate(() => document.body.classList.add('open')); await p.waitForTimeout(700); }
    const r = await p.evaluate(() => {
      const dk = document.querySelector('#dock').getBoundingClientRect(), sc = document.querySelector('#scroll');
      const vert = document.body.classList.contains('vertical');
      const vis = [...document.querySelectorAll('#items .item img')].filter(i => { const q = i.getBoundingClientRect(), s = sc.getBoundingClientRect();
        return q.width > 0 && q.right > s.left && q.left < s.right && q.bottom > s.top && q.top < s.bottom; });
      const cnt = document.querySelector('#items .item.multi .cnt');
      return { dk: [dk.left, dk.top, dk.right, dk.bottom], W: innerWidth, H: innerHeight, vert, visible: vis.length, broken: vis.filter(i => !i.complete || !i.naturalWidth).length,
        over: document.body.classList.contains('overflow'), right: !document.querySelector('#right').classList.contains('off'),
        cnt: cnt ? getComputedStyle(cnt).opacity : 'none', pos: vert ? sc.scrollTop : sc.scrollLeft };
    });
    const [l, t, rr, bt] = r.dk;
    if (rr - l < 20 || bt - t < 20) bad('bar has no size');
    if (l < -2 || t < -2 || rr > r.W + 2 || bt > r.H + 2) bad(`bar off screen ${r.dk.map(Math.round)}`);
    if (!r.visible) bad('no icons visible'); if (r.broken) bad(r.broken + ' icons did not load');
    if (r.cnt !== '1' && r.cnt !== 'none') await p.waitForTimeout(300);
    if (r.over) {
      if (!r.right) bad('apps overflow but no right arrow');
      await p.click('#right', { force: true }); await p.waitForTimeout(450);
      const pos = await p.evaluate(v => { const sc = document.querySelector('#scroll'); return v ? sc.scrollTop : sc.scrollLeft; }, r.vert);
      if (!(pos > r.pos)) bad('right arrow does not scroll');
      await p.evaluate(() => { const sc = document.querySelector('#scroll'); sc.scrollLeft = sc.scrollTop = 0; });
      await p.waitForTimeout(200);
    } else if (r.visible < 24) bad(`only ${r.visible} of 24 apps visible and no scrolling`);
    const cnt = await p.evaluate(() => { const c = document.querySelector('#items .item.multi .cnt'); return c ? getComputedStyle(c).opacity : 'none'; });
    if (cnt !== '1') bad('window count not shown: ' + cnt);
    // hover the app with two windows: two previews, on screen
    const it = await p.$('#items .item.multi');
    await it.hover({ force: true }); await p.waitForTimeout(800);
    const th = await p.evaluate(() => { const t = document.querySelector('#thumbs'); if (!t) return null; const q = t.getBoundingClientRect();
      return { n: t.querySelectorAll('.th').length, pics: t.querySelectorAll('.pic img').length, box: [q.left, q.top, q.right, q.bottom] }; });
    if (d !== 'drawer') {
      if (!th) bad('no window previews on hover');
      else { if (th.n !== 2 || th.pics !== 2) bad(`previews ${th.n}/${th.pics} instead of 2`);
        const [a, c, e2, f] = th.box; if (a < -1 || c < -1 || e2 > r.W + 1 || f > r.H + 1) bad(`previews off screen ${th.box.map(Math.round)}`); }
    }
    await p.mouse.move(2, 2); await p.waitForTimeout(450);
    if (errs.length) bad('script error: ' + errs[0]);
    p.off('pageerror', onErr); n++; if (n % 40 === 0) console.error(n + ' checks');
  } catch (x) { fails.push(`${d} @${e}: test crashed: ${String(x.message).split('\n')[0]}`); try { await pages[e].close(); } catch (_) {} }
  await b.close();
  console.log(`${all.length} designs x 4 edges = ${n} checks, ${fails.length} problems`);
  fails.forEach(f => console.log('  ' + f));
  process.exit(fails.length ? 1 : 0);
})();
