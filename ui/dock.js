// Glassify Dock
const $ = s => document.querySelector(s);
let apps = [], cfg = null;

function applyCfg() {
  document.body.className = cfg.style;
  document.documentElement.style.setProperty('--a', (cfg.opacity / 100).toFixed(2));
  document.documentElement.style.setProperty('--size', cfg.size + 'px');
  document.documentElement.style.setProperty('--accent', cfg.accent);
}

function render() {
  const box = $('#items');
  const start = `<div class="item start" data-k="start" title="Start"><img src="img/logo.png"></div><div class="sep"></div>`;
  box.innerHTML = start + apps.map((a, i) => `<div class="item ${a.windows.length ? 'open' : ''} ${a.active ? 'active' : ''}" data-i="${i}">
      <img src="${a.icon || 'img/win/folder.png'}"><span class="ind"></span></div>`).join('');
  box.querySelectorAll('.item').forEach(el => {
    el.onclick = () => {
      if (el.dataset.k === 'start') { pywebview.api.start(); return; }
      const a = apps[+el.dataset.i];
      if (!a.windows.length) { el.classList.add('bounce'); setTimeout(() => el.classList.remove('bounce'), 1200); }
      pywebview.api.click(a);
    };
    el.oncontextmenu = e => { e.preventDefault(); pywebview.api.open_glassify(); };
    el.onmouseenter = () => {
      const t = $('#tip'); const a = el.dataset.k === 'start' ? { name: 'Start' } : apps[+el.dataset.i];
      t.textContent = a.windows && a.windows.length ? a.windows[0].title : a.name;
      const r = el.getBoundingClientRect();
      t.style.left = Math.max(4, r.left + r.width / 2 - t.offsetWidth / 2) + 'px'; t.style.top = (r.top - 44) + 'px'; t.style.opacity = 1;
      el.previousElementSibling && el.previousElementSibling.classList.add('near');
      el.nextElementSibling && el.nextElementSibling.classList.add('near');
    };
    el.onmouseleave = () => { $('#tip').style.opacity = 0; box.querySelectorAll('.near').forEach(x => x.classList.remove('near')); };
  });
}

// tell the window which part is the dock (plus head-room for magnified icons and the tooltip)
function syncRegion() {
  const r = $('#dock').getBoundingClientRect(), k = window.devicePixelRatio || 1;
  const top = Math.max(0, r.top - 64), radius = cfg && cfg.style === 'fullbar' ? 0 : 28;
  pywebview.api.set_region(r.left * k - 4, top * k, (r.width + 8) * k, (r.bottom - top + 6) * k, radius * k);
}

function tick() {
  const d = new Date();
  $('#clock b').textContent = d.toLocaleTimeString(cfg && cfg.lang === 'fa' ? 'fa-IR' : 'en-GB', { hour: '2-digit', minute: '2-digit' });
  $('#clock small').textContent = d.toLocaleDateString(cfg && cfg.lang === 'fa' ? 'fa-IR' : 'en-GB', { day: 'numeric', month: 'short' });
}

async function refresh() {
  try {
    const next = await pywebview.api.state();
    const sig = JSON.stringify(next.map(a => [a.name, a.windows.length, a.active, !!a.icon]));
    if (sig !== refresh.sig) { refresh.sig = sig; apps = next; render(); setTimeout(syncRegion, 50); }
  } catch (e) { /* keep the last good state */ }
}

async function start() {
  cfg = await pywebview.api.settings(); applyCfg(); tick(); await refresh();
  setInterval(tick, 10000); setInterval(refresh, 1500);
  setInterval(async () => { const c = await pywebview.api.settings(); if (JSON.stringify(c) !== JSON.stringify(cfg)) { if (c.blur !== cfg.blur) pywebview.api.set_blur(c.blur); cfg = c; applyCfg(); setTimeout(syncRegion, 450); } }, 2000);
}
// demo mode (design previews inside Glassify): dock.html?demo=<style>&a=<0..100>
const demo = new URLSearchParams(location.search).get('demo');
if (demo) {
  const q = new URLSearchParams(location.search);
  cfg = { style: demo, opacity: +(q.get('a') || 35), size: 48, lang: 'en', accent: q.get('accent') || '#6E73FF' };
  applyCfg();
  const names = ['this-pc', 'folder', 'music', 'film', 'games', 'apps', 'code', 'downloads'];
  apps = names.map((n, i) => ({ name: n, icon: 'img/themes/aurora/' + n + '.png', windows: i < 3 ? [{ title: n }] : [], active: i === 1 }));
  render(); tick();
  window.pywebview = { api: { click() {}, start() {}, open_glassify() {}, set_region() {} } };
} else {
  let started = false;
  const go = () => { if (!started && window.pywebview && pywebview.api && pywebview.api.state) { started = true; start(); } };
  window.addEventListener('pywebviewready', go); setInterval(go, 300);
}
