// Glassify Dock
const $ = s => document.querySelector(s);
let apps = [], cfg = null;

function applyCfg() {
  document.body.className = cfg.style + (cfg.compact ? ' compact' : '');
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
      el.classList.remove('pressed'); void el.offsetWidth; el.classList.add('pressed'); setTimeout(() => el.classList.remove('pressed'), 520);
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
  shape();
}

// shapes that need per-icon positions: arc / smile (curve) and coverflow (icons turn to the middle)
function shape() {
  const its = [...document.querySelectorAll('#items .item')], n = its.length, st = cfg ? cfg.style : '';
  const sz = parseFloat(getComputedStyle(document.body).getPropertyValue('--size')) || 40;
  const bend = Math.round(Math.min(sz * 0.75, 12 + n * 1.5));
  document.documentElement.style.setProperty('--bend', bend + 'px');
  its.forEach((el, i) => {
    const x = n > 1 ? (i / (n - 1)) * 2 - 1 : 0;          // -1 .. 1 from left to right
    el.style.marginBottom = st === 'arc' ? (bend * (1 - x * x)).toFixed(1) + 'px' : st === 'smile' ? (bend * x * x).toFixed(1) + 'px' : '';
    el.style.setProperty('--ry', st === 'coverflow' ? (x * -50).toFixed(1) + 'deg' : '0deg');
  });
}

// tell the window which part is the dock (plus head-room for magnified icons and the tooltip)
function syncRegion(wide) {
  const k = window.devicePixelRatio || 1;
  if (wide === true) { pywebview.api.set_region(0, 0, innerWidth * k, innerHeight * k, 0); return; }   // drawer opening: room to grow
  const r = $('#dock').getBoundingClientRect();
  const top = Math.max(0, r.top - 64), radius = cfg && cfg.style === 'fullbar' ? 0 : 28;
  pywebview.api.set_region(r.left * k - 4, top * k, (r.width + 8) * k, (r.bottom - top + 6) * k, radius * k);
}

const LOC = { en: 'en-GB', fa: 'fa-IR', tr: 'tr-TR', ar: 'ar', az: 'az-Latn-AZ', es: 'es-ES', it: 'it-IT', pt: 'pt-BR', de: 'de-DE', fr: 'fr-FR' };
const PEEK = { en: 'Show the Windows taskbar (tray icons)', fa: 'نمایش تسک‌بار ویندوز (آیکون‌های کنار ساعت)', tr: 'Windows görev çubuğunu göster (bildirim simgeleri)',
  ar: 'إظهار شريط مهام ويندوز (أيقونات الإشعارات)', az: 'Windows tapşırıq panelini göstər (bildiriş ikonları)', es: 'Mostrar la barra de Windows (iconos de notificación)',
  it: 'Mostra la barra di Windows (icone di notifica)', pt: 'Mostrar a barra do Windows (ícones de notificação)', de: 'Windows-Taskleiste zeigen (Infobereich)', fr: 'Afficher la barre Windows (icônes de notification)' };
function tick() {
  const d = new Date();
  $('#clock b').textContent = d.toLocaleTimeString(LOC[cfg && cfg.lang] || 'en-GB', { hour: '2-digit', minute: '2-digit' });
  $('#clock small').textContent = d.toLocaleDateString(LOC[cfg && cfg.lang] || 'en-GB', { day: 'numeric', month: 'short' });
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
  // drawer: open wide while the mouse is on it, shrink back after
  $('#dock').addEventListener('mouseenter', () => { if (cfg.style === 'drawer') { syncRegion(true); } });
  $('#dock').addEventListener('mouseleave', () => { if (cfg.style === 'drawer') setTimeout(syncRegion, 500); });
  // the clock opens the Windows taskbar for a moment (tray icons, Wi-Fi, sound)
  $('#clock').title = PEEK[cfg.lang] || PEEK.en;
  $('#clock').onclick = () => pywebview.api.peek();
  setInterval(tick, 10000); setInterval(refresh, 1500);
  setInterval(async () => { const c = await pywebview.api.settings(); if (JSON.stringify(c) !== JSON.stringify(cfg)) { if (c.blur !== cfg.blur) pywebview.api.set_blur(c.blur); cfg = c; applyCfg(); shape(); setTimeout(syncRegion, 450); } }, 2000);
}
// demo mode (design previews inside Glassify): dock.html?demo=<style>&a=<0..100>
const demo = new URLSearchParams(location.search).get('demo');
if (demo) {
  const q = new URLSearchParams(location.search);
  cfg = { style: demo, opacity: +(q.get('a') || 35), size: +(q.get('s') || 48), compact: q.get('c') === '1', lang: 'en', accent: q.get('accent') || '#6E73FF' };
  applyCfg();
  const names = ['this-pc', 'folder', 'music', 'film', 'games', 'apps', 'code', 'downloads'];
  apps = names.map((n, i) => ({ name: n, icon: 'img/themes/aurora/' + n + '.png', windows: i < 3 ? [{ title: n }] : [], active: i === 1 }));
  window.pywebview = { api: { click() {}, start() {}, open_glassify() {}, set_region() {}, peek() {} } };
  render(); tick();
  if (demo === 'drawer') document.body.classList.add('open');
} else {
  let started = false;
  const go = () => { if (!started && window.pywebview && pywebview.api && pywebview.api.state) { started = true; start(); } };
  window.addEventListener('pywebviewready', go); setInterval(go, 300);
}
