// Glassify Dock
const $ = s => document.querySelector(s);
let apps = [], cfg = null;
const ICON = {};                 // icon key -> data url (each picture crosses the bridge once)

const LOC = { en: 'en-GB', fa: 'fa-IR', tr: 'tr-TR', ar: 'ar', az: 'az-Latn-AZ', es: 'es-ES', it: 'it-IT', pt: 'pt-BR', de: 'de-DE', fr: 'fr-FR' };
const TXT = {
  peek: { en: 'Hidden icons', fa: 'آیکون‌های پنهان', tr: 'Gizli simgeler', ar: 'الأيقونات المخفية', az: 'Gizli ikonlar', es: 'Iconos ocultos', it: 'Icone nascoste', pt: 'Ícones ocultos', de: 'Ausgeblendete Symbole', fr: 'Icônes masquées' },
  quick: { en: 'Wi-Fi, Bluetooth, sound', fa: 'وای‌فای، بلوتوث، صدا', tr: 'Wi-Fi, Bluetooth, ses', ar: 'Wi-Fi، بلوتوث، الصوت', az: 'Wi-Fi, Bluetooth, səs', es: 'Wi-Fi, Bluetooth, sonido', it: 'Wi-Fi, Bluetooth, audio', pt: 'Wi-Fi, Bluetooth, som', de: 'WLAN, Bluetooth, Ton', fr: 'Wi-Fi, Bluetooth, son' },
  kbd: { en: 'Touch keyboard', fa: 'کیبورد مجازی', tr: 'Dokunmatik klavye', ar: 'لوحة المفاتيح اللمسية', az: 'Toxunma klaviaturası', es: 'Teclado táctil', it: 'Tastiera virtuale', pt: 'Teclado virtual', de: 'Bildschirmtastatur', fr: 'Clavier tactile' },
  lang: { en: 'Keyboard language', fa: 'زبان کیبورد', tr: 'Klavye dili', ar: 'لغة لوحة المفاتيح', az: 'Klaviatura dili', es: 'Idioma del teclado', it: 'Lingua tastiera', pt: 'Idioma do teclado', de: 'Tastatursprache', fr: 'Langue du clavier' },
  clock: { en: 'Notifications and calendar', fa: 'اعلان‌ها و تقویم', tr: 'Bildirimler ve takvim', ar: 'الإشعارات والتقويم', az: 'Bildirişlər və təqvim', es: 'Notificaciones y calendario', it: 'Notifiche e calendario', pt: 'Notificações e calendário', de: 'Benachrichtigungen und Kalender', fr: 'Notifications et calendrier' },
};
const t = k => (TXT[k][cfg && cfg.lang] || TXT[k].en);

function applyCfg() {
  const b = document.body;
  b.className = cfg.style + (cfg.compact ? ' compact' : '') + (cfg.blur ? ' frost' : '') + (b.classList.contains('open') ? ' open' : '') + (b.classList.contains('demo') ? ' demo' : '') + (b.classList.contains('play') ? ' play' : '');
  const r = document.documentElement.style;
  r.setProperty('--a', (cfg.opacity / 100).toFixed(2));
  r.setProperty('--size', cfg.size + 'px');
  r.setProperty('--accent', cfg.accent);
  fit();
}

// ------------------------------------------------------------------ apps
function iconOf(a) { return ICON[a.icon] || (a.icon && a.icon.startsWith('img/') ? a.icon : '') || 'img/win/folder.png'; }

function render() {
  const box = $('#items');
  box.innerHTML = apps.map((a, i) => `<div class="item ${a.windows.length ? 'open' : ''} ${a.active ? 'active' : ''}" data-i="${i}">
      <img src="${iconOf(a)}" decoding="async"><span class="ind"></span></div>`).join('');
  shape(); fit();
}

// small changes (a window opened, focus moved) only flip classes; no rebuild, no flicker
function patch() {
  const els = $('#items').children;
  apps.forEach((a, i) => {
    const el = els[i]; if (!el) return;
    el.classList.toggle('open', a.windows.length > 0);
    el.classList.toggle('active', !!a.active);
    const img = el.firstElementChild, src = iconOf(a);
    if (img.getAttribute('src') !== src) img.setAttribute('src', src);
  });
}

function bind() {
  const box = $('#items');
  box.onclick = e => {
    const el = e.target.closest('.item'); if (!el) return;
    el.classList.remove('pressed'); void el.offsetWidth; el.classList.add('pressed'); setTimeout(() => el.classList.remove('pressed'), 520);
    const a = apps[+el.dataset.i];
    if (!a.windows.length) { el.classList.add('bounce'); setTimeout(() => el.classList.remove('bounce'), 1200); }
    pywebview.api.click(a);
  };
  box.oncontextmenu = e => { e.preventDefault(); pywebview.api.open_glassify(); };
  box.onmouseover = e => {
    const el = e.target.closest('.item'); if (!el || el === bind.hover) return;
    bind.hover = el;
    box.querySelectorAll('.near').forEach(x => x.classList.remove('near'));
    el.previousElementSibling && el.previousElementSibling.classList.add('near');
    el.nextElementSibling && el.nextElementSibling.classList.add('near');
    const a = apps[+el.dataset.i]; tip(a.windows && a.windows.length ? a.windows[0].title : a.name, el);
  };
  box.onmouseleave = () => { bind.hover = null; $('#tip').style.opacity = 0; box.querySelectorAll('.near').forEach(x => x.classList.remove('near')); };
  $('#start').onclick = () => pywebview.api.start();
  $('#start').onmouseenter = e => tip('Start', e.currentTarget);
  $('#start').onmouseleave = () => $('#tip').style.opacity = 0;
  // too many apps: scroll with the wheel, drag, or the arrows
  const sc = $('#scroll');
  sc.addEventListener('wheel', e => { sc.scrollBy({ left: (e.deltaY || e.deltaX) * 1.2, behavior: 'smooth' }); e.preventDefault(); }, { passive: false });
  let drag = null;
  sc.addEventListener('pointerdown', e => { drag = { x: e.clientX, s: sc.scrollLeft, moved: false }; });
  addEventListener('pointermove', e => { if (!drag) return; const dx = e.clientX - drag.x; if (Math.abs(dx) > 6) drag.moved = true; if (drag.moved) sc.scrollLeft = drag.s - dx; });
  addEventListener('pointerup', () => { if (drag && drag.moved) { const stop = ev => { ev.stopPropagation(); ev.preventDefault(); }; sc.addEventListener('click', stop, { capture: true, once: true }); } drag = null; });
  $('#left').onclick = () => sc.scrollBy({ left: -sc.clientWidth * .7, behavior: 'smooth' });
  $('#right').onclick = () => sc.scrollBy({ left: sc.clientWidth * .7, behavior: 'smooth' });
  sc.addEventListener('scroll', arrows, { passive: true });
  // tray corner
  $('#peek').onclick = () => pywebview.api.peek();
  $('#quick').onclick = () => pywebview.api.quick_settings();
  $('#lang').onclick = () => pywebview.api.switch_lang();
  $('#kbd').onclick = () => pywebview.api.keyboard();
  $('#clock').onclick = () => pywebview.api.notifications();
  [['#peek', 'peek'], ['#kbd', 'kbd'], ['#quick', 'quick'], ['#lang', 'lang'], ['#clock', 'clock']].forEach(([s, k]) => {
    $(s).onmouseenter = e => tip(t(k), e.currentTarget); $(s).onmouseleave = () => $('#tip').style.opacity = 0;
  });
}

function tip(text, el) {
  const tp = $('#tip'); tp.textContent = text;
  const r = el.getBoundingClientRect();
  tp.style.left = Math.max(4, Math.min(innerWidth - tp.offsetWidth - 4, r.left + r.width / 2 - tp.offsetWidth / 2)) + 'px';
  tp.style.top = (r.top - 40) + 'px'; tp.style.opacity = 1;
}

// the dock never grows wider than the screen: the app strip scrolls instead
function fit() {
  const sc = $('#scroll'); if (!sc) return;
  sc.style.maxWidth = 'none';
  const other = $('#dock').offsetWidth - sc.offsetWidth;
  sc.style.maxWidth = innerWidth > 300 ? Math.max(160, innerWidth - other - 40) + 'px' : 'none';
  arrows();
}
function arrows() {
  const sc = $('#scroll'), over = sc.scrollWidth > sc.clientWidth + 2;
  document.body.classList.toggle('overflow', over);
  $('#left').classList.toggle('off', !over || sc.scrollLeft < 4);
  $('#right').classList.toggle('off', !over || sc.scrollLeft > sc.scrollWidth - sc.clientWidth - 4);
}

// shapes that need per-icon positions: curves and coverflow
const CURVES = {
  arc: x => 1 - x * x, smile: x => x * x,
  wavy: x => (Math.sin(x * Math.PI * 2) + 1) / 2, vee: x => Math.abs(x), peak: x => 1 - Math.abs(x),
  stairs: x => (x + 1) / 2, zigzag: (x, i) => i % 2, ripple: x => (Math.cos(x * Math.PI * 3) + 1) / 2,
  hill: x => Math.exp(-x * x * 3), sway: x => (Math.sin(x * Math.PI) + 1) / 2,
};
function shape() {
  const its = [...document.querySelectorAll('#items .item')], n = its.length, st = cfg ? cfg.style : '';
  const sz = cfg ? cfg.size : 40, f = CURVES[st];
  const bend = Math.round(Math.min(sz * 0.75, 12 + n * 1.5));
  document.documentElement.style.setProperty('--bend', bend + 'px');
  its.forEach((el, i) => {
    const x = n > 1 ? (i / (n - 1)) * 2 - 1 : 0;
    el.style.marginBottom = f ? (bend * f(x, i)).toFixed(1) + 'px' : '';
    el.style.setProperty('--ry', st === 'coverflow' ? (x * -50).toFixed(1) + 'deg' : '0deg');
    el.style.setProperty('--i', i);
  });
}

// tell the window which part is the dock (plus head-room for magnified icons and the tooltip)
function syncRegion(wide) {
  const k = window.devicePixelRatio || 1;
  if (wide === true) { syncRegion.last = 'wide'; pywebview.api.set_region(0, 0, innerWidth * k, innerHeight * k, 0); return; }
  const r = $('#dock').getBoundingClientRect();
  const top = Math.max(0, r.top - 64), radius = cfg && cfg.style === 'fullbar' ? 0 : 28;
  const key = [r.left, top, r.width, r.bottom].map(Math.round).join(',');
  if (key === syncRegion.last) return;                      // nothing moved: leave the window alone
  syncRegion.last = key;
  pywebview.api.set_region(r.left * k - 4, top * k, (r.width + 8) * k, (r.bottom - top + 6) * k, radius * k);
  barRect();
}
// tell Python where the bar itself is, for the frosted blur under it (designs with no bar get none)
function barRect() {
  const d = $('#dock'), cs = getComputedStyle(d), k = window.devicePixelRatio || 1, r = d.getBoundingClientRect();
  const bg = cs.backgroundColor, img = cs.backgroundImage;
  const hasBar = (img && img !== 'none') || !/rgba\(.*,\s*0\)$|transparent/.test(bg);
  const rad = Math.min(parseFloat(cs.borderTopLeftRadius) || 0, r.height / 2) * 2;
  pywebview.api.bar_rect(hasBar ? r.left * k : 0, r.top * k, hasBar ? r.width * k : 0, r.height * k, rad * k);
}

function tick() {
  const d = new Date(), loc = LOC[cfg && cfg.lang] || 'en-GB';
  $('#clock b').textContent = d.toLocaleTimeString(loc, { hour: '2-digit', minute: '2-digit' });
  $('#clock small').textContent = d.toLocaleDateString(loc, { day: 'numeric', month: 'short' });
}

async function tray() {
  try {
    const s = await pywebview.api.tray();
    $('#quick').classList.toggle('offline', !s.net);
    $('#lang').textContent = s.lang || '';
    $('#lang').style.display = s.lang ? '' : 'none';
    const b = $('#batt');
    if (s.battery) { b.style.display = ''; b.querySelector('i').style.width = s.battery.pct + '%'; b.classList.toggle('charging', s.battery.charging); b.title = s.battery.pct + '%'; }
    else b.style.display = 'none';
  } catch (e) { }
}

async function refresh() {
  if (refresh.busy) return;
  refresh.busy = true;
  try {
    const next = await pywebview.api.state();
    const need = [...new Set(next.map(a => a.icon).filter(k => k && !(k in ICON)))];
    if (need.length) Object.assign(ICON, await pywebview.api.icons(need));
    const ids = next.map(a => a.id).join('|');
    const sig = a => a.map(x => [x.windows.length, x.active, x.icon].join()).join('|');
    const prev = apps; apps = next;
    if (ids !== refresh.ids) { refresh.ids = ids; render(); requestAnimationFrame(() => syncRegion()); }
    else if (sig(next) !== sig(prev)) patch();
  } catch (e) { /* keep the last good state */ }
  refresh.busy = false;
}

function addCss(css) { if (!css) return; let s = document.getElementById('extra'); if (!s) { s = document.createElement('style'); s.id = 'extra'; document.head.appendChild(s); } s.textContent = css; }
async function start() {
  try { addCss(await pywebview.api.extra_css()); } catch (e) { }
  cfg = await pywebview.api.settings(); applyCfg(); bind(); tick(); tray(); await refresh();
  pywebview.api.set_blur(cfg.blur); setTimeout(barRect, 300);
  $('#dock').addEventListener('mouseenter', () => { if (cfg.style === 'drawer') syncRegion(true); });
  $('#dock').addEventListener('mouseleave', () => { if (cfg.style === 'drawer') setTimeout(() => syncRegion(), 500); });
  addEventListener('resize', () => { fit(); syncRegion(); });
  setInterval(tick, 10000); setInterval(refresh, 1200); setInterval(tray, 5000);
  // a new design shows up within a moment: the window stays wide open while the design changes, so nothing gets cut off
  setInterval(async () => {
    const c = await pywebview.api.settings();
    if (JSON.stringify(c) === JSON.stringify(cfg)) return;
    if (c.blur !== cfg.blur) pywebview.api.set_blur(c.blur);
    const restyle = c.style !== cfg.style || c.size !== cfg.size || c.compact !== cfg.compact;
    if (restyle) syncRegion(true);
    cfg = c; applyCfg(); shape();
    if (restyle) setTimeout(() => syncRegion(), 450);
  }, 600);
}

// demo mode (design previews inside Glassify): dock.html?demo=<style>&a=<0..100>
const demo = new URLSearchParams(location.search).get('demo');
if (demo) {
  const q = new URLSearchParams(location.search);
  document.body.classList.add('demo');
  cfg = { style: demo, opacity: +(q.get('a') || 35), size: +(q.get('s') || 48), compact: q.get('c') === '1', lang: q.get('l') || 'en', accent: q.get('accent') || '#6E73FF' };
  const names = ['this-pc', 'folder', 'music', 'film', 'games', 'apps', 'code', 'downloads'];
  apps = names.map((n, i) => ({ id: n, name: n, icon: 'img/themes/aurora/' + n + '.png', windows: i < 3 ? [{ title: n }] : [], active: i === 1 }));
  window.pywebview = { api: { click() {}, start() {}, open_glassify() {}, set_region() {}, peek() {}, keyboard() {}, quick_settings() {}, notifications() {}, switch_lang() {} } };
  applyCfg(); render(); bind(); tick();
  if (demo === 'drawer') document.body.classList.add('open');
  addEventListener('resize', fit); addEventListener('load', fit);
  // the Glassify window can change the preview without reloading it
  addEventListener('message', e => {
    if (!e.data) return;
    if ('play' in e.data) document.body.classList.toggle('play', !!e.data.play);
    if (e.data.css) addCss(e.data.css);
    if (e.data.cfg) { cfg = Object.assign(cfg, e.data.cfg); applyCfg(); shape(); }
  });
  if (q.get('play') === '1') document.body.classList.add('play');
} else {
  let started = false;
  const go = () => { if (!started && window.pywebview && pywebview.api && pywebview.api.state) { started = true; start(); } };
  window.addEventListener('pywebviewready', go); setInterval(go, 300);
}
