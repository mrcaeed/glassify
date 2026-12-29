// the Mac family: the same magnifying bar, in several looks (colourful round icons)
// the screen edge the dock sits on: left/right make it a column
const EDGE = () => (cfg && cfg.edge) || 'bottom';
const VERT = () => EDGE() === 'left' || EDGE() === 'right';
// a page element as a rectangle in window pixels, so Windows' own panels can be moved next to it
const rectOf = el => { const r = el.getBoundingClientRect(), k = devicePixelRatio || 1; return [r.left * k, r.top * k, r.width * k, r.height * k].map(Math.round); };
const isMac = st => st === 'mac' || /^mac(os|3d|dark|glass|clay|pills|pillsdark|pillsglass|pillsvivid|pillsmono|pillsdusk|pillsaurora|pillsocean|pillsrose|pillsnight)$/.test(st || '') || /^gen-mac-/.test(st || '');
// Design studio: every layout in every colour theme ("gen-<layout>-<theme>"): 10 layouts x 30 themes
const GEN_LAYOUTS = { bar: '', pills: 'pills', islands: 'islands', floating: 'floating', mac: 'mac', neon: 'neon', line: 'gline', bubbles: 'bubbles', slab: 'gslab', duo: 'gduo' };
const GEN_THEMES = {   // first colour, second colour, glow, text
  ocean: ['#1e6bd6', '#14b8c4', '#6ee7ff', '#fff'], sunset: ['#ff7a45', '#c2367a', '#ffc078', '#fff'], forest: ['#1f7a4d', '#7cb342', '#b9f6ca', '#fff'],
  grape: ['#6a3de8', '#b13cc8', '#d0a8ff', '#fff'], rose: ['#e8577c', '#f7a1b5', '#ffd1dc', '#fff'], gold: ['#b8860b', '#f2c94c', '#fff1b8', '#1c1405'],
  ice: ['#bfe6ff', '#ffffff', '#e6f7ff', '#0f2233'], midnight: ['#0b1026', '#25306b', '#7a8cff', '#fff'], lava: ['#3a0b0b', '#e2401c', '#ff9a3c', '#fff'],
  mint: ['#9ff2d4', '#e8fff6', '#5ce0b0', '#073b2c'], coffee: ['#4b2e1e', '#a9714b', '#f0c9a0', '#fff'], steel: ['#3c4654', '#9aa7b6', '#e1e8f0', '#fff'],
  candy: ['#ff6ec7', '#7afcff', '#fff', '#fff'], aurora: ['#12c2a0', '#6a5cff', '#a6fff0', '#fff'], peach: ['#ffb38a', '#ffd6a5', '#fff0e0', '#3a1d0c'],
  cyber: ['#0a0f1f', '#141a33', '#00f0ff', '#d8fcff'], toxic: ['#0d1a05', '#2b4a0a', '#a6ff00', '#eaffd0'], royal: ['#14206b', '#5b2aa8', '#ffd76a', '#fff'],
  sakura: ['#ffd1e1', '#fff5f8', '#ff8fb5', '#4a1027'], desert: ['#c2864f', '#ecc48e', '#fff1d6', '#2e1a07'], arctic: ['#e6f3ff', '#9fc9f2', '#ffffff', '#0b2440'],
  ember: ['#2a0e05', '#8a2b0b', '#ff6a2b', '#ffe3d1'], lagoon: ['#006d77', '#83c5be', '#edf6f9', '#fff'], berry: ['#5b0e2d', '#a4133c', '#ff4d6d', '#fff'],
  slate: ['#1f2933', '#3e4c59', '#9aa5b1', '#fff'], lime: ['#c6f432', '#e9ff9a', '#7ab800', '#1d2a00'], sky: ['#7ec8ff', '#d4ecff', '#ffffff', '#08304f'],
  ink: ['#05060a', '#1a1c24', '#ffffff', '#fff'], pearl: ['#f4f1ec', '#dcd6cc', '#ffffff', '#24201a'], rainbow: ['#ff5f6d', '#5f9dff', '#ffd86b', '#fff'],
  nebula: ['#2b1055', '#d53369', '#ff9ef0', '#fff'], jade: ['#00543c', '#3fb68b', '#b8ffe0', '#fff'], copper: ['#5a2e12', '#c87533', '#ffd2a6', '#fff'],
  plasma: ['#3a00ff', '#ff00c8', '#9ff', '#fff'], dune: ['#e7c9a0', '#f7ead6', '#fff8ee', '#3b2610'], storm: ['#232b3a', '#5d6b85', '#b8d2ff', '#fff'],
};
function genParts(st) { const m = /^gen-([a-z]+)-([a-z]+)$/.exec(st || ''); return m && GEN_LAYOUTS[m[1]] !== undefined && GEN_THEMES[m[2]] ? [m[1], m[2]] : null; }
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
  const g = genParts(cfg.style);
  b.className = (g ? 'gen L-' + g[0] + ' ' + GEN_LAYOUTS[g[0]] + ' ' : '') + (isMac(cfg.style) && cfg.style !== 'mac' && !g ? 'mac ' : '') + (cfg.style === 'pillslight' || /^macpills/.test(cfg.style) ? 'pills ' : '') + (/^macpills/.test(cfg.style) ? 'macp ' : '') + (/^(heartbeat|helix|bounce|tide)$/.test(cfg.style) ? 'wavy ' : '') + cfg.style + (cfg.compact ? ' compact' : '') + (cfg.blur ? ' frost' : '') + (b.classList.contains('open') ? ' open' : '') + (b.classList.contains('demo') ? ' demo' : '') + (b.classList.contains('play') ? ' play' : '') + ' edge-' + EDGE() + (VERT() ? ' vertical' : '');
  const r = document.documentElement.style;
  r.setProperty('--a', (cfg.opacity / 100).toFixed(2));
  r.setProperty('--size', cfg.size + 'px');
  r.setProperty('--accent', cfg.accent);
  r.setProperty('--tint', cfg.tint || cfg.accent);
  clearTimeout(fit.t); fit.t = setTimeout(fit, 480);       // the class list was rebuilt: work out the scroll arrows again
  if (g) { const t = GEN_THEMES[g[1]]; ['--g1', '--g2', '--glow', '--ink'].forEach((k, i) => r.setProperty(k, t[i])); }           // the wallpaper's own colour, for designs that wear it
  fit();
}

// ------------------------------------------------------------------ apps
function iconOf(a) { return ICON[a.icon] || (a.icon && a.icon.startsWith('img/') ? a.icon : '') || 'img/themes/aurora/apps.png'; }

function render() {
  const box = $('#items');
  box.innerHTML = apps.map((a, i) => `<div class="item ${a.windows.length ? 'open' : ''} ${a.windows.length > 1 ? 'multi' : ''} ${a.active ? 'active' : ''}" data-i="${i}">
      <img src="${iconOf(a)}" decoding="async"><span class="ind"></span><b class="cnt">${a.windows.length}</b></div>`).join('');
  shape(); fit();
}

// small changes (a window opened, focus moved) only flip classes; no rebuild, no flicker
function patch() {
  const els = $('#items').children;
  apps.forEach((a, i) => {
    const el = els[i]; if (!el) return;
    el.classList.toggle('open', a.windows.length > 0);
    el.classList.toggle('active', !!a.active);
    el.classList.toggle('multi', a.windows.length > 1);
    const c = el.querySelector('.cnt'); if (c && c.textContent !== String(a.windows.length)) c.textContent = a.windows.length;
    const img = el.firstElementChild, src = iconOf(a);
    if (img.getAttribute('src') !== src) img.setAttribute('src', src);
  });
}

function bind() {
  const box = $('#items');
  box.onclick = e => {
    const el = e.target.closest('.item'); if (!el || reorder.justDropped) return;
    el.classList.remove('pressed'); void el.offsetWidth; el.classList.add('pressed'); setTimeout(() => el.classList.remove('pressed'), 520);
    const a = apps[+el.dataset.i];
    if (!a.windows.length) { el.classList.add('bounce'); setTimeout(() => el.classList.remove('bounce'), 1200); }
    if (a.windows.length > 1 && !a.active) { thumbs(el, a, true); return; }   // several windows: pick one from the previews
    hideThumbs(true);
    pywebview.api.click(a);
  };
  box.oncontextmenu = e => { e.preventDefault(); hideThumbs(true); const el = e.target.closest('.item'); if (!el) return; const a = apps[+el.dataset.i];
    // the app's own Windows menu (jump list: recent files, new window, pin...), exactly as on the Windows taskbar
    pywebview.api.native_menu(a, rectOf(el.querySelector('img') || el)).then(ok => { if (!ok) menu(el, a); }).catch(() => menu(el, a)); };
  $('#start').oncontextmenu = e => { e.preventDefault(); pywebview.api.open_glassify(); };
  document.addEventListener('click', e => { if (!e.target.closest('#menu')) closeMenu(); if (!e.target.closest('#thumbs, .item')) hideThumbs(true); if (!e.target.closest('#panel')) closePanel(); });
  addEventListener('blur', () => closePanel());
  addEventListener('keydown', e => { if (e.key === 'Escape') { closeMenu(); hideThumbs(true); } });
  box.onmouseover = e => {
    const el = e.target.closest('.item'); if (!el || el === bind.hover) return;
    bind.hover = el;
    box.querySelectorAll('.near').forEach(x => x.classList.remove('near'));
    el.previousElementSibling && el.previousElementSibling.classList.add('near');
    el.nextElementSibling && el.nextElementSibling.classList.add('near');
    const a = apps[+el.dataset.i]; tip(a.windows && a.windows.length ? a.windows[0].title : a.name, el);
    clearTimeout(thumbs.wait);
    if (a.windows && a.windows.length && !$('#menu')) thumbs.wait = setTimeout(() => bind.hover === el && thumbs(el, a), $('#thumbs') ? 60 : 450);
    else hideThumbs();
  };
  box.onmouseleave = () => { clearTimeout(thumbs.wait); hideThumbs(); bind.hover = null; $('#tip').style.opacity = 0; box.querySelectorAll('.near').forEach(x => x.classList.remove('near')); };
  const dk = $('#dock');
  // Mac style: magnify only while the mouse is on the bar, or on an icon that has already grown above it
  addEventListener('mousemove', e => {
    if (!cfg || !isMac(cfg.style) || $('#menu')) return;
    const r = dk.getBoundingClientRect();
    let top = r.top;
    if (magnify.on) document.querySelectorAll('.item img').forEach(i => { const q = i.getBoundingClientRect(); if (e.clientX >= q.left && e.clientX <= q.right) top = Math.min(top, q.top); });
    if (e.clientX >= r.left && e.clientX <= r.right && e.clientY >= top && e.clientY <= r.bottom) { magnifyOn(); magnify(e); }
    else magnifyOff();
  });
  dk.addEventListener('mouseleave', () => magnifyOff());
  document.documentElement.addEventListener('mouseleave', () => magnifyOff());
  $('#start').onclick = () => pywebview.api.start();
  $('#start').onmouseenter = e => tip('Start', e.currentTarget);
  $('#start').onmouseleave = () => $('#tip').style.opacity = 0;
  // too many apps: scroll with the wheel, drag, or the arrows
  const sc = $('#scroll');
  sc.addEventListener('wheel', e => { const d = (e.deltaY || e.deltaX) * 1.2; sc.scrollBy(VERT() ? { top: d, behavior: 'smooth' } : { left: d, behavior: 'smooth' }); e.preventDefault(); }, { passive: false });
  let drag = null;
  // press an icon and drag it left or right: it moves there, the others make room, and the order is kept
  box.addEventListener('pointerdown', e => {
    if (e.button !== 0 || VERT()) return;                  // on a side edge the strip just scrolls
    const el = e.target.closest('.item'); if (!el) return;
    reorder.cur = { el, x: e.clientX, id: e.pointerId, on: false, tx: 0 };
    e.stopPropagation();                                     // not the strip scrolling
  });
  addEventListener('pointermove', e => reorder.move(e));
  addEventListener('pointerup', e => reorder.end(e));
  addEventListener('pointercancel', e => reorder.end(e));
  sc.addEventListener('pointerdown', e => { drag = { x: VERT() ? e.clientY : e.clientX, s: VERT() ? sc.scrollTop : sc.scrollLeft, moved: false }; });
  addEventListener('pointermove', e => { if (!drag) return; const dx = (VERT() ? e.clientY : e.clientX) - drag.x; if (Math.abs(dx) > 6) drag.moved = true; if (drag.moved) { if (VERT()) sc.scrollTop = drag.s - dx; else sc.scrollLeft = drag.s - dx; } });
  addEventListener('pointerup', () => { if (drag && drag.moved) { const stop = ev => { ev.stopPropagation(); ev.preventDefault(); }; sc.addEventListener('click', stop, { capture: true, once: true }); } drag = null; });
  $('#left').onclick = () => sc.scrollBy(VERT() ? { top: -sc.clientHeight * .7, behavior: 'smooth' } : { left: -sc.clientWidth * .7, behavior: 'smooth' });
  $('#right').onclick = () => sc.scrollBy(VERT() ? { top: sc.clientHeight * .7, behavior: 'smooth' } : { left: sc.clientWidth * .7, behavior: 'smooth' });
  sc.addEventListener('scroll', arrows, { passive: true });
  // tray corner
  $('#peek').onclick = () => pywebview.api.peek(rectOf($('#peek')));
  $('#quick').onclick = e => { e.stopPropagation(); togglePanel('quick', $('#quick')); };
  // mouse wheel over the Wi-Fi/sound button: volume up or down, like the Windows taskbar
  $('#quick').addEventListener('wheel', e => { e.preventDefault(); e.stopPropagation();
    pywebview.api.volume_step(e.deltaY < 0 ? 2 : -2).then(v => { const s = $('#pVol'); if (s && v != null) { s.value = v; $('#pVolN').textContent = v; } tip((cfg && cfg.lang === 'fa' ? 'صدا ' : 'Volume ') + (v ?? ''), $('#quick')); }); }, { passive: false });
  $('#lang').onclick = async () => {
    // the new language shows on the button as soon as Windows has switched (no waiting for the next check)
    let r = null; try { r = await pywebview.api.switch_lang(); } catch (e) { }
    if (typeof r === 'string' && r) { $('#lang').textContent = r; $('#lang').style.display = ''; } else tray();
  };
  $('#kbd').onclick = () => pywebview.api.keyboard();
  ['#peek', '#kbd', '#lang', '#quick', '#clock'].forEach(s => $(s).addEventListener('pointerdown', e => { const b = e.currentTarget; b.classList.remove('tap'); void b.offsetWidth; b.classList.add('tap'); }));
  // music bar
  $('#mPlay').onclick = () => { $('#media').classList.toggle('playing'); pywebview.api.media_cmd('play'); };
  $('#mNext').onclick = () => pywebview.api.media_cmd('next');
  $('#mPrev').onclick = () => pywebview.api.media_cmd('prev');
  $('#media').querySelector('.mtxt').onmouseenter = e => { const m = showMedia.m; if (m) tip(m.title + (m.artist ? ' — ' + m.artist : ''), $('#media')); };
  $('#media').querySelector('.mtxt').onmouseleave = () => $('#tip').style.opacity = 0;
  $('#clock').onclick = e => { e.stopPropagation(); togglePanel('clock', $('#clock')); };
  [['#peek', 'peek'], ['#kbd', 'kbd'], ['#quick', 'quick'], ['#lang', 'lang'], ['#clock', 'clock']].forEach(([s, k]) => {
    $(s).onmouseenter = e => tip(t(k), e.currentTarget); $(s).onmouseleave = () => $('#tip').style.opacity = 0;
  });
}

// ------------------------------------------------------------------ moving icons by dragging
const reorder = {
  cur: null, justDropped: false,
  move(e) {
    const m = this.cur; if (!m || e.pointerId !== m.id) return;
    const box = $('#items');
    if (!m.on) {
      if (Math.abs(e.clientX - m.x) < 6) return;
      m.on = true;
      try { m.el.setPointerCapture(e.pointerId); } catch (_) { }
      magnifyOff(); closeMenu(); $('#tip').style.opacity = 0;
      // the places ("slots") stay where they are; only which icon sits in which slot changes
      m.slots = [...box.children].map(x => { const r = x.getBoundingClientRect(); return r.left + r.width / 2; });
      m.idx = [...box.children].indexOf(m.el); m.grab = m.x - m.slots[m.idx];
      document.body.classList.add('reorder'); m.el.classList.add('dragging');
    }
    e.preventDefault();
    const c = e.clientX - m.grab;
    let to = 0;
    m.slots.forEach((x, i) => { if (Math.abs(x - c) < Math.abs(m.slots[to] - c)) to = i; });
    if (to !== m.idx) {
      const kids = [...box.children], others = kids.filter(x => x !== m.el);
      const was = new Map(kids.map((x, i) => [x, i]));
      others.splice(to, 0, m.el);
      others.forEach(x => box.appendChild(x));
      others.forEach((x, i) => {                               // the others glide to their new places
        const from = was.get(x); if (x === m.el || from === i) return;
        x.animate([{ translate: (m.slots[from] - m.slots[i]) + 'px 0' }, { translate: '0 0' }], { duration: 180, easing: 'cubic-bezier(.2,.8,.3,1)' });
      });
      m.idx = to;
    }
    m.tx = c - m.slots[m.idx]; m.el.style.translate = m.tx + 'px 0';
  },
  end(e) {
    const m = this.cur; if (!m || e.pointerId !== m.id) return;
    this.cur = null;
    if (!m.on) return;
    document.body.classList.remove('reorder'); m.el.classList.remove('dragging');
    m.el.animate([{ translate: m.tx + 'px 0' }, { translate: '0 0' }], { duration: 160, easing: 'ease-out' }); m.el.style.translate = '';
    const order = [...$('#items').children].map(x => apps[+x.dataset.i]).filter(Boolean);
    apps = order; refresh.ids = apps.map(a => a.id).join('|'); refresh.hold = Date.now() + 2500;
    this.justDropped = true; setTimeout(() => this.justDropped = false, 60);    // the click that ends a drag opens nothing
    render();
    if (!document.body.classList.contains('demo')) pywebview.api.save_order(apps.map(a => a.id));
  },
};

// ------------------------------------------------------------------ music bar
async function media() {
  let m = null;
  if (cfg && cfg.media !== false) { try { m = await pywebview.api.media(); } catch (e) { } }
  showMedia(m);
}
function showMedia(m) {
  const box = $('#media'), had = !box.hidden;
  showMedia.m = m;
  if (!m) { if (had) { box.hidden = true; fit(); syncRegion(); } return; }
  if (m.key !== showMedia.key) {
    showMedia.key = m.key;
    $('#mTitle').textContent = m.title; $('#mArtist').textContent = m.artist || '';
    box.style.setProperty('--art', m.thumb ? `url("${m.thumb}")` : '');
    $('#mArt').classList.toggle('none', !m.thumb);
  }
  box.classList.toggle('playing', !!m.playing);
  if (!had) { box.hidden = false; fit(); requestAnimationFrame(() => { syncRegion.last = ''; syncRegion(); }); }
}

// right-click menu: a small glass pill above the app
const MI = {
  new: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  restore: '<svg viewBox="0 0 24 24"><rect x="5" y="6" width="14" height="12" rx="2"/></svg>',
  minimize: '<svg viewBox="0 0 24 24"><path d="M6 17h12"/></svg>',
  close: '<svg viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17"/></svg>',
  folder: '<svg viewBox="0 0 24 24"><path d="M3 7h6l2 2h10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
  glassify: '<svg viewBox="0 0 24 24"><path d="M12 3l7 6-7 12-7-12z"/></svg>',
};
const ML = {
  new: { en: 'New window', fa: 'پنجره جدید', tr: 'Yeni pencere', ar: 'نافذة جديدة', az: 'Yeni pəncərə', es: 'Nueva ventana', it: 'Nuova finestra', pt: 'Nova janela', de: 'Neues Fenster', fr: 'Nouvelle fenêtre' },
  restore: { en: 'Show', fa: 'نمایش', tr: 'Göster', ar: 'إظهار', az: 'Göstər', es: 'Mostrar', it: 'Mostra', pt: 'Mostrar', de: 'Anzeigen', fr: 'Afficher' },
  minimize: { en: 'Minimize', fa: 'کوچک کردن', tr: 'Simge durumuna küçült', ar: 'تصغير', az: 'Kiçilt', es: 'Minimizar', it: 'Riduci', pt: 'Minimizar', de: 'Minimieren', fr: 'Réduire' },
  close: { en: 'Close', fa: 'بستن', tr: 'Kapat', ar: 'إغلاق', az: 'Bağla', es: 'Cerrar', it: 'Chiudi', pt: 'Fechar', de: 'Schließen', fr: 'Fermer' },
  folder: { en: 'Open file location', fa: 'محل فایل', tr: 'Dosya konumunu aç', ar: 'فتح موقع الملف', az: 'Fayl yerini aç', es: 'Abrir ubicación', it: 'Apri percorso file', pt: 'Abrir local do arquivo', de: 'Dateipfad öffnen', fr: 'Ouvrir l\'emplacement' },
  glassify: { en: 'Glassy settings', fa: 'تنظیمات Glassy', tr: 'Glassy ayarları', ar: 'إعدادات Glassy', az: 'Glassy ayarları', es: 'Ajustes de Glassy', it: 'Impostazioni Glassy', pt: 'Configurações do Glassy', de: 'Glassify-Einstellungen', fr: 'Réglages Glassy' },
};
function menu(el, a) {
  closeMenu();
  const open = a.windows && a.windows.length, lang = cfg && cfg.lang;
  const acts = ['new'].concat(open ? ['restore', 'minimize', 'close'] : [], a.exe ? ['folder'] : [], ['glassify']);
  const m = document.createElement('div'); m.id = 'menu';
  m.innerHTML = `<b class="mt">${a.name}</b>` + acts.map(k => `<button data-a="${k}" title="${ML[k][lang] || ML[k].en}">${MI[k]}<span>${ML[k][lang] || ML[k].en}</span></button>`).join('');
  document.body.appendChild(m);
  syncRegion(true);                                          // the menu sits above the bar: let it receive clicks
  const r = el.getBoundingClientRect();
  m.style.left = Math.max(6, Math.min(innerWidth - m.offsetWidth - 6, r.left + r.width / 2 - m.offsetWidth / 2)) + 'px';
  m.style.top = Math.max(2, r.top - m.offsetHeight - 10) + 'px';
  m.querySelectorAll('button').forEach(b => b.onclick = ev => { ev.stopPropagation(); pywebview.api.app_action(a, b.dataset.a); closeMenu(); });
  $('#tip').style.opacity = 0;
}
// Hover previews: a picture of each of the app's windows (Chrome with two windows shows two), click one to bring it up,
// x closes it: what the Windows taskbar does on hover
function thumbs(el, a, now) {
  if (!a.windows.length || (cfg && cfg.style === 'drawer')) return;
  clearTimeout(hideThumbs.t);
  let p = $('#thumbs');
  if (!p) { p = document.createElement('div'); p.id = 'thumbs'; document.body.appendChild(p);
    p.onmouseenter = () => clearTimeout(hideThumbs.t); p.onmouseleave = () => hideThumbs(); }
  p.dataset.app = a.id;
  const ws = a.windows.slice(0, 8);
  p.innerHTML = ws.map(w => `<div class="th" data-h="${w.hwnd}">
      <div class="tt"><img src="${iconOf(a)}"><span>${(w.title || a.name).replace(/[<&]/g, c => c === '<' ? '&lt;' : '&amp;')}</span><i title="Close">✕</i></div>
      <div class="pic">${w.min ? '<em>—</em>' : ''}</div></div>`).join('');
  $('#tip').style.opacity = 0;
  syncRegion(true);                                          // the previews sit above the bar: let them take clicks
  place();
  p.classList.add('show');
  p.querySelectorAll('.th').forEach(t => t.onclick = ev => {
    ev.stopPropagation(); const h = +t.dataset.h;
    if (ev.target.tagName === 'I') { pywebview.api.close_window(h); t.remove(); if (!p.children.length) hideThumbs(true); else place(); return; }
    pywebview.api.focus_window(h); hideThumbs(true);
  });
  pywebview.api.thumbs(ws.map(w => w.hwnd)).then(m => {
    if (!$('#thumbs') || p.dataset.app !== a.id) return;
    p.querySelectorAll('.th').forEach(t => { const u = m[t.dataset.h]; if (u) t.querySelector('.pic').innerHTML = `<img src="${u}">`; });
    place();
  }).catch(() => {});
  function place() {
    const r = el.getBoundingClientRect(), e = EDGE();
    if (e === 'left' || e === 'right') {
      const x = e === 'left' ? r.right + 12 : r.left - p.offsetWidth - 12;
      p.style.left = Math.max(4, Math.min(innerWidth - p.offsetWidth - 4, x)) + 'px';
      p.style.top = Math.max(4, Math.min(innerHeight - p.offsetHeight - 4, r.top + r.height / 2 - p.offsetHeight / 2)) + 'px';
    } else {
      p.style.left = Math.max(4, Math.min(innerWidth - p.offsetWidth - 4, r.left + r.width / 2 - p.offsetWidth / 2)) + 'px';
      p.style.top = (e === 'top' ? r.bottom + 12 : Math.max(2, r.top - p.offsetHeight - 14)) + 'px';
    }
  }
}
function hideThumbs(now) {
  clearTimeout(hideThumbs.t);
  const go = () => { const p = $('#thumbs'); if (!p) return; p.remove(); if (!$('#menu')) { syncRegion.last = ''; syncRegion(); } };
  if (now) go(); else hideThumbs.t = setTimeout(go, 350);
}
// ---------------------------------------------------------------- small widgets on the taskbar
// chosen on Glassy's Widgets page; they sit at the start of the bar, after the apps, or in the tray, as the user likes
const MINI_ICON = { weather: '', usd: '💵', eur: '💶', coin: '🪙', cpu: '⚙️', ram: '🧠', battery: '🔋', date: '📅' };
const WX_ICON = { 0: '☀️', 1: '🌤️', 2: '⛅', 3: '☁️', 45: '🌫️', 48: '🌫️', 61: '🌧️', 63: '🌧️', 65: '🌧️', 71: '🌨️', 73: '🌨️', 75: '❄️', 80: '🌦️', 95: '⛈️' };
const wxIcon = c => WX_ICON[Object.keys(WX_ICON).map(Number).filter(x => x <= c).pop() ?? 0];
function placeMinis() {
  const m = $('#minis'), at = cfg && cfg.minisAt;
  if (at === 'start') $('#start').after(m); else if (at === 'end') $('#right').after(m); else $('#clock').before(m);
  m.classList.toggle('in-tray', at !== 'start' && at !== 'end');
  m.hidden = !(cfg && cfg.minis && cfg.minis.length);
}
async function minis(data) {
  const m = $('#minis'), keys = (cfg && cfg.minis) || []; placeMinis();
  if (!keys.length) { m.innerHTML = ''; return; }
  const d = data || await pywebview.api.minis(keys).catch(() => ({})) || {};
  const fa = cfg.lang === 'fa', n = v => Number(v).toLocaleString(fa ? 'fa-IR' : 'en-US');
  const rate = sym => (d.rates || []).find(r => r.sym === sym);
  const val = k => {
    const s = d.stats || {};
    if (k === 'weather') return d.weather && d.weather.t != null ? [wxIcon(d.weather.code), n(Math.round(d.weather.t)) + '°', d.weather.city] : null;
    if (k === 'usd' || k === 'eur' || k === 'coin') { const r = rate(k === 'coin' ? 'coin-emami' : k); return r ? [MINI_ICON[k], n(r.price), (fa ? r.fa : r.en) + (r.change != null ? ` ${r.change > 0 ? '▲' : r.change < 0 ? '▼' : ''}${Math.abs(r.change).toFixed(1)}%` : '')] : null; }
    if (k === 'cpu') return s.cpu != null ? [MINI_ICON.cpu, n(s.cpu) + '%', fa ? 'پردازنده' : 'CPU'] : null;
    if (k === 'ram') return s.ram != null ? [MINI_ICON.ram, n(s.ram) + '%', fa ? 'رم' : 'Memory'] : null;
    if (k === 'battery') return s.battery != null ? [s.charging ? '⚡' : MINI_ICON.battery, n(s.battery) + '%', fa ? 'باتری' : 'Battery'] : null;
    if (k === 'date') { const t = new Date(); return [MINI_ICON.date, t.toLocaleDateString('fa-IR-u-ca-persian', { day: 'numeric', month: 'short' }), t.toLocaleDateString('fa-IR-u-ca-persian', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })]; }
    return null;
  };
  m.innerHTML = keys.map(k => { const v = val(k); return v ? `<div class="tb mini" data-k="${k}" data-tip="${esc(v[2] || '')}"><i>${v[0]}</i><b>${v[1]}</b></div>` : ''; }).join('');
  m.querySelectorAll('.mini').forEach(x => { x.onmouseenter = () => tip(x.dataset.tip, x); x.onmouseleave = () => { $('#tip').style.opacity = 0; }; });
  fit(); syncRegion();
}

// ---------------------------------------------------------------- Glassy's own glass panels
// Windows 11 keeps its Quick Settings and calendar in a shell layer no program can move, so they always open in the
// corner. These panels open right next to the button that was clicked, on any edge, in any design.
const PT = {
  wifi: { en: 'Wi-Fi', fa: 'وای‌فای' }, sound: { en: 'Sound', fa: 'صدا' }, bright: { en: 'Brightness', fa: 'نور صفحه' },
  none: { en: 'No networks found', fa: 'شبکه‌ای پیدا نشد' }, conn: { en: 'Connected', fa: 'وصل' }, joining: { en: 'Connecting…', fa: 'در حال وصل شدن…' },
  bt: { en: 'Bluetooth', fa: 'بلوتوث' }, net: { en: 'Network', fa: 'شبکه' }, more: { en: 'Windows panel', fa: 'پنل ویندوز' },
  notes: { en: 'Notifications', fa: 'اعلان‌ها' }, time: { en: 'Date & time', fa: 'تاریخ و ساعت' }, today: { en: 'Today', fa: 'امروز' },
  load: { en: 'Looking for networks…', fa: 'در حال پیدا کردن شبکه‌ها…' },
};
const pt = k => (PT[k][cfg && cfg.lang] || PT[k].en);
const esc = s => String(s).replace(/[<&"]/g, c => ({ '<': '&lt;', '&': '&amp;', '"': '&quot;' }[c]));
function togglePanel(kind, btn) {
  const p = $('#panel');
  if (p && p.dataset.kind === kind) return closePanel();
  closePanel(); closeMenu(); hideThumbs(true);
  const el = document.createElement('div'); el.id = 'panel'; el.dataset.kind = kind; el.dir = cfg && /^(fa|ar)$/.test(cfg.lang) ? 'rtl' : 'ltr';
  document.body.appendChild(el); el.onclick = e => e.stopPropagation();
  $('#tip').style.opacity = 0;
  syncRegion(true);
  if (kind === 'clock') clockPanel(el); else quickPanel(el);
  placePanel(el, btn); requestAnimationFrame(() => el.classList.add('show'));
  el._btn = btn;
}
function closePanel() {
  const p = $('#panel'); if (!p) return;
  clearInterval(p._t); p.remove(); if (!$('#menu') && !$('#thumbs')) { syncRegion.last = ''; syncRegion(); }
}
function placePanel(p, btn) {
  const r = btn.getBoundingClientRect(), d = $('#dock').getBoundingClientRect(), e = EDGE(), g = 12;
  let x, y;
  if (e === 'left' || e === 'right') {
    x = e === 'left' ? d.right + g : d.left - p.offsetWidth - g;
    y = r.top + r.height / 2 - p.offsetHeight / 2;
  } else {
    x = r.left + r.width / 2 - p.offsetWidth / 2;
    y = e === 'top' ? d.bottom + g : d.top - p.offsetHeight - g;
  }
  p.style.left = Math.round(Math.max(6, Math.min(innerWidth - p.offsetWidth - 6, x))) + 'px';
  p.style.top = Math.round(Math.max(6, Math.min(innerHeight - p.offsetHeight - 6, y))) + 'px';
  p.classList.toggle('from-top', e === 'top');
}
const BARS = s => `<span class="bars">${[25, 50, 75].map(v => `<i class="${s >= v ? 'on' : ''}"></i>`).join('')}<i class="${s >= 90 ? 'on' : ''}"></i></span>`;
// Like Windows' Quick Settings: Wi-Fi, Bluetooth and airplane tiles (click = on/off, arrow = its list), then sliders
const QI = { wifi: '<svg viewBox="0 0 24 24"><path d="M2 8.5a15 15 0 0 1 20 0M5 12a10 10 0 0 1 14 0M8.5 15.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1.3"/></svg>',
  bt: '<svg viewBox="0 0 24 24"><path d="M7 7l10 10-5 4V3l5 4L7 17"/></svg>',
  air: '<svg viewBox="0 0 24 24"><path d="M21 15.5v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V8.5l-8 5v2l8-2.5V18l-2 1.5V21l3.5-1 3.5 1v-1.5L13 18v-5z"/></svg>' };
const DEV_ICON = { audio: '🎧', input: '🖱️', phone: '📱', other: '🔷' };
Object.assign(PT, { air: { en: 'Airplane mode', fa: 'حالت هواپیما' }, on: { en: 'On', fa: 'روشن' }, off: { en: 'Off', fa: 'خاموش' },
  btNone: { en: 'No paired devices', fa: 'دستگاهی جفت نشده' }, btOff: { en: 'Bluetooth is off', fa: 'بلوتوث خاموشه' },
  dis: { en: 'Disconnect', fa: 'قطع' }, con: { en: 'Connect', fa: 'وصل' }, notConn: { en: 'Not connected', fa: 'وصل نیست' },
  add: { en: 'Add device', fa: 'افزودن دستگاه' }, sets: { en: 'More settings', fa: 'تنظیمات بیشتر' }, wait: { en: 'Working…', fa: 'صبر کن…' },
  btLoad: { en: 'Looking for devices…', fa: 'در حال پیدا کردن دستگاه‌ها…' } });
function quickPanel(p) {
  p.innerHTML = `<div class="view main">
    <div class="tiles">${['wifi', 'bt', 'air'].map(k => `<div class="tile" data-k="${k}"><button class="tog">${QI[k]}</button>${k !== 'air' ? '<button class="more">›</button>' : ''}<b>${pt(k === 'bt' ? 'bt' : k)}</b><small></small></div>`).join('')}</div>
    <div class="row"><span class="ico">🔊</span><b>${pt('sound')}</b><input type="range" id="pVol" min="0" max="100"><em id="pVolN"></em></div>
    <div class="row" id="pBrRow" hidden><span class="ico">☀</span><b>${pt('bright')}</b><input type="range" id="pBr" min="0" max="100"><em id="pBrN"></em></div>
    <div class="acts"><button data-s="network">${pt('net')}</button><button data-s="windows-quick">${pt('more')}</button></div></div>
    <div class="view sub" hidden><div class="ph"><button class="back">‹</button><b></b><span class="ssid"></span><button class="subtog"></button></div><div class="nets"></div><div class="acts"></div></div>`;
  if (p.dir === 'rtl') { p.querySelectorAll('.more').forEach(b => b.textContent = '‹'); p.querySelector('.back').textContent = '›'; }
  p.querySelectorAll('.acts button[data-s]').forEach(b => b.onclick = () => { closePanel(); pywebview.api.open_settings(b.dataset.s); });
  const vol = p.querySelector('#pVol'), volN = p.querySelector('#pVolN'), ico = p.querySelector('.row .ico');
  let vt; vol.oninput = () => { volN.textContent = vol.value; clearTimeout(vt); vt = setTimeout(() => pywebview.api.set_volume(+vol.value, null), 60); };
  ico.onclick = () => { ico.classList.toggle('muted'); pywebview.api.set_volume(null, ico.classList.contains('muted')); };
  const br = p.querySelector('#pBr'), brN = p.querySelector('#pBrN');
  p.querySelectorAll('input[type=range]').forEach(r => r.closest('.row').addEventListener('wheel', e => { e.preventDefault(); e.stopPropagation();
    r.value = Math.max(0, Math.min(100, +r.value + (e.deltaY < 0 ? 2 : -2))); r.dispatchEvent(new Event('input')); }, { passive: false }));
  let bt; br.oninput = () => { brN.textContent = br.value; clearTimeout(bt); bt = setTimeout(() => pywebview.api.set_brightness(+br.value), 250); };
  vol.value = 50; volN.textContent = '';
  const R = p._radio = { wifi: null, bt: null, air: null }, re = () => placePanel(p, p._btn || $('#quick'));
  const paint = () => p.querySelectorAll('.tile').forEach(t => { const v = R[t.dataset.k];
    t.classList.toggle('on', !!v); t.classList.toggle('na', v == null); t.querySelector('small').textContent = v == null ? '' : pt(v ? 'on' : 'off');
    if (t.dataset.k === 'wifi' && v && p._ssid) t.querySelector('small').textContent = p._ssid; });
  paint();
  p.querySelectorAll('.tile .tog').forEach(b => b.onclick = () => { const k = b.parentNode.dataset.k; if (R[k] == null) return;
    R[k] = !R[k]; paint(); pywebview.api.radio_set(k, R[k]).then(ok => { if (!ok) closePanel(); else if (p.isConnected) setTimeout(() => radioLoad(), 1200); }); });
  p.querySelectorAll('.tile .more').forEach(b => b.onclick = () => openSub(p, b.parentNode.dataset.k));
  const radioLoad = () => pywebview.api.radio_state().then(s => { if (!p.isConnected) return; Object.assign(R, s); paint(); if (p._sub === 'bt') btView(p); }).catch(() => {});
  radioLoad();
  pywebview.api.quick_state().then(s => {
    if (!p.isConnected) return;
    if (s.vol != null) { vol.value = s.vol; volN.textContent = s.vol; ico.classList.toggle('muted', !!s.mute); } else p.querySelector('.row').classList.add('off');
    p._ssid = s.ssid || ''; p._nets = s.nets; paint(); if (p._sub === 'wifi') wifiView(p); re();
  }).catch(() => {});
  pywebview.api.brightness().then(v => { if (v == null || !p.isConnected) return; p.querySelector('#pBrRow').hidden = false; br.value = v; brN.textContent = v; re(); }).catch(() => {});
  p.querySelector('.back').onclick = () => { p._sub = null; p.querySelector('.sub').hidden = true; p.querySelector('.main').hidden = false; re(); };
}
function openSub(p, k) {
  p._sub = k; p.querySelector('.main').hidden = true; const v = p.querySelector('.sub'); v.hidden = false;
  v.querySelector('.ph b').textContent = pt(k); v.querySelector('.ssid').textContent = '';
  const tg = v.querySelector('.subtog'); tg.onclick = () => { const on = !p._radio[k]; p._radio[k] = on; pywebview.api.radio_set(k, on).then(() => setTimeout(() => p.isConnected && openSub(p, k), 1500)); openSub(p, k); };
  tg.className = 'subtog' + (p._radio[k] ? ' on' : ''); tg.hidden = p._radio[k] == null;
  if (k === 'wifi') wifiView(p); else btView(p);
}
function wifiView(p) {
  const v = p.querySelector('.sub'), box = v.querySelector('.nets'), s = { ssid: p._ssid, nets: p._nets };
  v.querySelector('.ssid').textContent = s.ssid || '';
  v.querySelector('.acts').innerHTML = `<button data-s="wifi">${pt('sets')}</button>`;
  v.querySelector('.acts button').onclick = () => { closePanel(); pywebview.api.open_settings('wifi'); };
  if (!s.nets) box.innerHTML = `<div class="muted">${pt('load')}</div>`;
  else box.innerHTML = s.nets.length ? s.nets.map(n => `<div class="net${n.ssid === s.ssid ? ' cur' : ''}" data-s="${esc(n.ssid)}">${BARS(n.signal)}<span>${esc(n.ssid)}</span>${n.secure ? '<small>🔒</small>' : ''}<em>${n.ssid === s.ssid ? pt('conn') : ''}</em></div>`).join('')
    : `<div class="muted">${pt('none')}</div>`;
  box.querySelectorAll('.net:not(.cur)').forEach(el => el.onclick = () => {
    el.querySelector('em').textContent = pt('joining');
    pywebview.api.wifi_connect(el.dataset.s).then(r => { if (r === 'settings') closePanel(); else setTimeout(() => p.isConnected && quickPanelRefresh(p, 'wifi'), 2500); });
  });
  placePanel(p, p._btn || $('#quick'));
}
function btView(p) {
  const v = p.querySelector('.sub'), box = v.querySelector('.nets');
  v.querySelector('.acts').innerHTML = `<button data-s="bt-add">${pt('add')}</button><button data-s="bluetooth">${pt('sets')}</button>`;
  v.querySelectorAll('.acts button').forEach(b => b.onclick = () => { closePanel(); pywebview.api.open_settings(b.dataset.s); });
  if (p._radio.bt === false) { box.innerHTML = `<div class="muted">${pt('btOff')}</div>`; return placePanel(p, p._btn || $('#quick')); }
  if (!p._bt) box.innerHTML = `<div class="muted">${pt('btLoad')}</div>`;
  const draw = list => {
    if (!p.isConnected || p._sub !== 'bt') return;
    box.innerHTML = list && list.length ? list.map((d, i) => `<div class="net dev${d.on ? ' cur' : ''}" data-i="${i}"><i class="di">${DEV_ICON[d.kind] || DEV_ICON.other}</i><span>${esc(d.name)}<small class="st">${d.on ? pt('conn') : pt('notConn')}</small></span><button class="db">${d.on ? pt('dis') : pt('con')}</button></div>`).join('')
      : `<div class="muted">${pt('btNone')}</div>`;
    box.querySelectorAll('.dev').forEach(el => { const d = list[+el.dataset.i], b = el.querySelector('.db');
      b.onclick = e => { e.stopPropagation(); b.textContent = pt('wait'); b.disabled = true;
        pywebview.api.bt_toggle(d.addr, d.name, !d.on).then(r => { if (r === 'settings') return closePanel(); setTimeout(load, 2500); }); }; });
    placePanel(p, p._btn || $('#quick'));
  };
  const load = () => pywebview.api.bt_list().then(l => { p._bt = l || []; draw(p._bt); }).catch(() => draw([]));
  if (p._bt) draw(p._bt); load();
}
function quickPanelRefresh(p, sub) { const b = p._btn; p.remove(); togglePanel('quick', b || $('#quick')); const n = $('#panel'); if (sub && n) setTimeout(() => n.isConnected && openSub(n, sub), 50); }
function clockPanel(p) {
  const lang = cfg && cfg.lang === 'fa' ? 'fa-IR' : (cfg && cfg.lang) || 'en';
  const now = new Date();
  let view = new Date(now.getFullYear(), now.getMonth(), 1);
  const draw = () => {
    const t = new Date();
    const time = t.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const day = t.toLocaleDateString(lang, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    const pers = t.toLocaleDateString('fa-IR-u-ca-persian', { day: 'numeric', month: 'long', year: 'numeric' });
    p.querySelector('.big').textContent = time; p.querySelector('.day').textContent = day; p.querySelector('.alt').textContent = pers;
  };
  const cal = () => {
    const y = view.getFullYear(), m = view.getMonth(), first = (new Date(y, m, 1).getDay() + 6) % 7, days = new Date(y, m + 1, 0).getDate();
    const wd = [...Array(7)].map((_, i) => new Date(2024, 0, 1 + i).toLocaleDateString(lang, { weekday: 'narrow' }));
    let h = wd.map(w => `<b>${w}</b>`).join('');
    for (let i = 0; i < first; i++) h += '<span></span>';
    for (let d = 1; d <= days; d++) {
      const isT = d === now.getDate() && m === now.getMonth() && y === now.getFullYear();
      h += `<span class="${isT ? 'today' : ''}">${new Date(y, m, d).toLocaleDateString(lang, { day: 'numeric' })}</span>`;
    }
    p.querySelector('.mon').textContent = view.toLocaleDateString(lang, { month: 'long', year: 'numeric' });
    p.querySelector('.grid').innerHTML = h;
  };
  p.innerHTML = `<div class="big"></div><div class="day"></div><div class="alt"></div>
    <div class="cal"><div class="ch"><button class="prev">‹</button><span class="mon"></span><button class="next">›</button></div><div class="grid"></div></div>
    <div class="acts"><button data-s="windows-notes">${pt('notes')}</button><button data-s="time">${pt('time')}</button><button class="tod">${pt('today')}</button></div>`;
  p.querySelector('.prev').onclick = () => { view = new Date(view.getFullYear(), view.getMonth() - 1, 1); cal(); };
  p.querySelector('.next').onclick = () => { view = new Date(view.getFullYear(), view.getMonth() + 1, 1); cal(); };
  p.querySelector('.tod').onclick = () => { view = new Date(now.getFullYear(), now.getMonth(), 1); cal(); };
  p.querySelectorAll('.acts button[data-s]').forEach(b => b.onclick = () => { closePanel(); pywebview.api.open_settings(b.dataset.s); });
  if (p.dir === 'rtl') { p.querySelector('.prev').textContent = '›'; p.querySelector('.next').textContent = '‹'; }
  draw(); cal(); p._t = setInterval(draw, 1000);
}
function closeMenu() { const m = $('#menu'); if (m) { m.remove(); syncRegion.last = ''; syncRegion(); } }

function tip(text, el) {
  const tp = $('#tip'); tp.textContent = text; tip.el = el;
  const pic = cfg && isMac(cfg.style) && el.classList.contains('item') ? el.querySelector('img') : null;
  const r = (pic || el).getBoundingClientRect();
  const e = EDGE();
  if (e === 'left' || e === 'right') {                      // beside the icon, toward the middle of the screen
    tp.style.left = (e === 'left' ? r.right + 10 : r.left - tp.offsetWidth - 10) + 'px';
    tp.style.top = Math.max(4, Math.min(innerHeight - tp.offsetHeight - 4, r.top + r.height / 2 - tp.offsetHeight / 2)) + 'px';
  } else {
    tp.style.left = Math.max(4, Math.min(innerWidth - tp.offsetWidth - 4, r.left + r.width / 2 - tp.offsetWidth / 2)) + 'px';
    tp.style.top = (e === 'top' ? r.bottom + 10 : r.top - (pic ? 34 : 40)) + 'px';
  }
  tp.style.opacity = 1;
}

// the dock never grows wider than the screen: the app strip scrolls instead
function fit() {
  const st0 = $('#start'), dk0 = $('#dock');
  if (st0 && dk0 && document.body.classList.contains('macp')) dk0.style.setProperty('--appsL', (VERT() ? st0.offsetTop : st0.offsetLeft) - 8 + 'px');
  const sc = $('#scroll'); if (!sc) return;
  sc.style.maxWidth = 'none'; sc.style.maxHeight = 'none';
  if (VERT()) {
    const other = $('#dock').offsetHeight - sc.offsetHeight;
    sc.style.maxHeight = innerHeight > 300 ? Math.max(160, innerHeight - other - 40) + 'px' : 'none';
  } else {
    const other = $('#dock').offsetWidth - sc.offsetWidth;
    sc.style.maxWidth = innerWidth > 300 ? Math.max(160, innerWidth - other - 40) + 'px' : 'none';
  }
  arrows();
}
function arrows() {
  const sc = $('#scroll'), v = VERT();
  const pos = v ? sc.scrollTop : sc.scrollLeft, len = v ? sc.scrollHeight : sc.scrollWidth, box = v ? sc.clientHeight : sc.clientWidth;
  const over = len > box + 2;
  document.body.classList.toggle('overflow', over);
  $('#left').classList.toggle('off', !over || pos < 4);
  $('#right').classList.toggle('off', !over || pos > len - box - 4);
}

// shapes that need per-icon positions: curves and coverflow
const CURVES = {
  arc: x => 1 - x * x, smile: x => x * x,
  wavy: x => (Math.sin(x * Math.PI * 2) + 1) / 2, vee: x => Math.abs(x), peak: x => 1 - Math.abs(x),
  stairs: x => (x + 1) / 2, zigzag: (x, i) => i % 2, ripple: x => (Math.cos(x * Math.PI * 3) + 1) / 2,
  hill: x => Math.exp(-x * x * 3), sway: x => (Math.sin(x * Math.PI) + 1) / 2,
  // heartbeat: flat, then the spike of a heart line, again and again
  heartbeat: (x, i) => [0.15, 0.1, 0.95, 0, 0.45, 0.12][i % 6],
  helix: (x, i) => (Math.sin(i * 1.15) + 1) / 2, bounce: x => Math.abs(Math.sin(x * Math.PI * 2)),
  tide: x => (Math.sin(x * Math.PI * 1.5 + 0.6) + 1) / 2,
};
function shape() {
  const its = [...document.querySelectorAll('#items .item')], n = its.length, st = cfg ? cfg.style : '';
  const sz = cfg ? cfg.size : 40, f = CURVES[st] || null, e = EDGE();   // on every edge the curve bends towards the middle of the screen
  const bend = Math.round(Math.min(sz * 0.75, 12 + n * 1.5));
  document.documentElement.style.setProperty('--bend', bend + 'px');
  its.forEach((el, i) => {
    const x = n > 1 ? (i / (n - 1)) * 2 - 1 : 0;
    const d = f ? bend * f(x, i) : 0;
    el.style.marginBottom = f && e === 'bottom' ? d.toFixed(1) + 'px' : '';
    el.style.translate = !f || e === 'bottom' ? '' : e === 'top' ? `0 ${d.toFixed(1)}px` : e === 'left' ? `${d.toFixed(1)}px 0` : `${(-d).toFixed(1)}px 0`;
    el.style.setProperty('--ry', st === 'coverflow' ? (x * -50).toFixed(1) + 'deg' : '0deg');
    el.style.setProperty('--i', i);
  });
}

// tell the window which part is the dock (plus head-room for magnified icons and the tooltip)
function syncRegion(wide) {
  const k = window.devicePixelRatio || 1;
  if (wide !== true && ($('#menu') || $('#thumbs') || $('#panel'))) return;  // a menu or the previews are open: keep the wide area
  if (wide === true) { syncRegion.last = 'wide'; pywebview.api.set_region(0, 0, innerWidth * k, innerHeight * k, 0); return; }
  if (magnify.on) return;                                     // Mac style: the dock is growing under the mouse
  const r = $('#dock').getBoundingClientRect(), e = EDGE();
  const radius = cfg && cfg.style === 'fullbar' ? 0 : 28;
  // the clickable part: the dock, plus room for its labels on the side that faces the middle of the screen
  let L = r.left - 4, T = r.top, R = r.right + 4, B = r.bottom + 6;
  if (e === 'bottom') T = Math.max(0, r.top - 64);
  else if (e === 'top') { T = 0; B = Math.min(innerHeight, r.bottom + 64); }
  else if (e === 'left') { L = 0; R = Math.min(innerWidth, r.right + 8); T = r.top - 4; }
  else { L = Math.max(0, r.left - 8); R = innerWidth; T = r.top - 4; }
  const key = [L, T, R, B, e].map(v => typeof v === 'number' ? Math.round(v) : v).join(',');
  if (key === syncRegion.last) return;                      // nothing moved: leave the window alone
  syncRegion.last = key;
  pywebview.api.set_region(L * k, T * k, (R - L) * k, (B - T) * k, radius * k, [r.left * k, r.top * k, r.width * k, r.height * k]);
}

// Mac style: icons grow smoothly with the mouse and push their neighbours apart (no flicker: positions are worked out
// in "icon units" from the item under the mouse, so growing icons never move the target under the cursor)
const REACH = 2.2;
function magnify(e) {
  if (!cfg || !isMac(cfg.style) || EDGE() !== 'bottom') return;
  const its = [$('#start'), ...document.querySelectorAll('#items .item')];
  let p = null;
  if (e) {
    const x = e.clientX;
    for (let i = 0; i < its.length; i++) {
      const r = its[i].getBoundingClientRect();
      if (x < r.left) { p = i; break; }                       // in the gap before this icon
      if (x <= r.right) { p = i + (x - r.left) / Math.max(1, r.width); break; }
    }
    if (p === null) p = its.length + (x - its[its.length - 1].getBoundingClientRect().right) / cfg.size;   // over the tray: fade out
    if (x < its[0].getBoundingClientRect().left) p = (x - its[0].getBoundingClientRect().left) / cfg.size;
  }
  // grow as much as the window has room for above the bar (the label needs ~38px), never more than 1.8x
  const room = $('#dock').getBoundingClientRect().top - 38, MAG = Math.max(1.2, Math.min(1.8, 1 + room / cfg.size));
  const frame = () => {
    its.forEach((el, i) => {
      const d = p === null ? 99 : Math.abs(i + .5 - p) / REACH;
      const m = d >= 1 ? 1 : 1 + (MAG - 1) * Math.cos(d * Math.PI / 2) ** 2;
      el.style.setProperty('--m', m.toFixed(3));
    });
    if (tip.el && $('#tip').style.opacity === '1') tip($('#tip').textContent, tip.el);
  };
  cancelAnimationFrame(magnify.raf); magnify.raf = requestAnimationFrame(frame);
}
function magnifyOn() {
  if (!cfg || !isMac(cfg.style) || EDGE() !== 'bottom' || magnify.on) return;
  clearTimeout(magnify.t); magnify.on = true; document.body.classList.add('magnify');
  if (!document.body.classList.contains('demo')) { syncRegion.last = ''; syncRegion(true); }
}
function magnifyOff() {
  if (!magnify.on) return;
  document.body.classList.remove('magnify'); magnify(null);
  clearTimeout(magnify.t);
  magnify.t = setTimeout(() => { magnify.on = false; fit(); syncRegion.last = ''; if (!$('#menu')) syncRegion(); }, 320);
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
  if (refresh.busy || reorder.cur) return;
  refresh.busy = true;
  try {
    const next = await pywebview.api.state();
    const need = [...new Set(next.map(a => a.icon).filter(k => k && !(k in ICON)))];
    if (need.length) Object.assign(ICON, await pywebview.api.icons(need));
    const ids = next.map(a => a.id).join('|');
    const sig = a => a.map(x => [x.windows.length, x.active, x.icon].join()).join('|');
    if (reorder.cur || Date.now() < (refresh.hold || 0)) { refresh.busy = false; return; }   // an icon is being moved
    const prev = apps; apps = next;
    if (ids !== refresh.ids) {
      const had = new Set((refresh.ids || '').split('|')), first = !refresh.ids;
      refresh.ids = ids; render(); requestAnimationFrame(() => syncRegion());
      // an app that was just pinned (or opened) may land past the end of a full dock: bring it into view
      const fresh = first ? -1 : next.findIndex(a => !had.has(a.id));
      if (fresh >= 0) requestAnimationFrame(() => { const el = $('#items').children[fresh]; if (el) { el.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'nearest' }); el.classList.add('bounce'); setTimeout(() => el.classList.remove('bounce'), 1200); } });
    }
    else if (sig(next) !== sig(prev)) patch();
  } catch (e) { /* keep the last good state */ }
  refresh.busy = false;
}

function addCss(css) { if (!css) return; let s = document.getElementById('extra'); if (!s) { s = document.createElement('style'); s.id = 'extra'; document.head.appendChild(s); } s.textContent = css; }
async function start() {
  try { addCss(await pywebview.api.extra_css()); } catch (e) { }
  cfg = await pywebview.api.settings(); applyCfg(); bind(); tick(); tray(); await refresh();
  $('#dock').addEventListener('mouseenter', () => { if (cfg.style === 'drawer') syncRegion(true); });
  // the drawer design grows its icons when it opens: check again whether the apps fit, so the arrows show
  $('#items').addEventListener('transitionend', e => { if (e.propertyName === 'width') { clearTimeout(fit.t); fit.t = setTimeout(fit, 60); } });
  $('#dock').addEventListener('mouseleave', () => { if (cfg.style === 'drawer') setTimeout(() => syncRegion(), 500); });
  addEventListener('resize', () => { fit(); syncRegion(); });
  setInterval(tick, 10000); setInterval(refresh, 1200); setInterval(tray, 3000); media(); setInterval(media, 1000);
  minis(); setInterval(() => { const k = (cfg && cfg.minis) || []; if (k.length) minis(); }, 5000);
  // a new design shows up within a moment: the window stays wide open while the design changes, so nothing gets cut off
  setInterval(async () => {
    const c = await pywebview.api.settings();
    if (JSON.stringify(c) === JSON.stringify(cfg)) return;
    if (c.blur !== cfg.blur) pywebview.api.set_blur(c.blur);
    if (c.media === false) showMedia(null);
    const restyle = c.style !== cfg.style || c.size !== cfg.size || c.compact !== cfg.compact || c.edge !== cfg.edge;
    if (restyle) syncRegion(true);
    const reMini = JSON.stringify(c.minis) !== JSON.stringify(cfg.minis) || c.minisAt !== cfg.minisAt;
    cfg = c; applyCfg(); shape(); if (reMini) minis();
    if (!isMac(c.style)) { magnify.on = false; document.body.classList.remove('magnify'); document.querySelectorAll('.item').forEach(x => x.style.removeProperty('--m')); }
    if (restyle) setTimeout(() => syncRegion(), 450);
  }, 600);
}

// demo mode (design previews inside Glassify): dock.html?demo=<style>&a=<0..100>
const demo = new URLSearchParams(location.search).get('demo');
if (demo) {
  const q = new URLSearchParams(location.search);
  document.body.classList.add('demo');
  cfg = { edge: q.get('e') || 'bottom', tint: q.get('tint') || '', style: demo, opacity: +(q.get('a') || 35), size: +(q.get('s') || 48), compact: q.get('c') === '1', lang: q.get('l') || 'en', accent: q.get('accent') || '#6E73FF' };
  const DEMO_APPS = ['googlechrome', 'firefoxbrowser', 'spotify', 'telegram', 'whatsapp', 'discord', 'youtube', 'steam'];   // Mac previews: colour app icons
  const names = ['this-pc', 'folder', 'music', 'film', 'games', 'apps', 'code', 'downloads'];
  const many = +(q.get('n') || 0); while (many && names.length < many) names.push(names[names.length % 8]);
  apps = names.map((n, i) => ({ id: n + i, name: n, icon: isMac(demo) && demo !== 'mac' ? 'img/demo-apps/' + DEMO_APPS[i % 8] + '.svg' : 'img/themes/aurora/' + n + '.png', windows: i < 3 ? (i === 0 ? [{ title: n, hwnd: 1 }, { title: n + ' 2', hwnd: 2 }] : [{ title: n, hwnd: 10 + i }]) : [], active: i === 1 }));
  window.pywebview = { api: { click() {}, start() {}, open_glassify() {}, set_region() {}, peek() {}, keyboard() {}, quick_settings() {}, notifications() {}, switch_lang() {}, save_order() {}, media_cmd() {}, focus_window() {}, close_window() {}, thumbs: async () => ({}), native_menu: async () => false } };
  applyCfg(); render(); bind(); tick();
  if (q.get('minis')) { cfg.minis = q.get('minis').split(','); cfg.minisAt = q.get('at') || 'tray';
    minis({ weather: { t: 14, code: 1, city: 'Tehran' }, stats: { cpu: 23, ram: 61, battery: 76 }, rates: [{ sym: 'usd', fa: 'دلار', en: 'Dollar', price: 0, change: .8 }] }); }
  if (/pills|gen-/.test(demo)) showMedia({ title: 'Night drive', artist: 'Glassy radio', playing: true, key: 'demo' });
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
