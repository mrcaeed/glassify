// All desktop widgets in one see-through window (one web engine instead of one per widget: far less memory).
// Each widget is an iframe of widgets.html (same page as before, in "host" mode); this page places them, lets you
// drag them, and tells Glassy which parts of the screen are widgets (only those take the mouse).
const API = () => (window.pywebview && pywebview.api) || null;
const slots = {};        // id -> { el, frame, w }
let ST = { dpi: 1, g: 100, lang: 'fa', sizes: {} };
const RAD = { round: 28, square: 8, leaf: 30, hexagon: 4, diamond: 4, triangle: 4 };

function px(w) {         // the widget's box in page pixels
  const [bw, bh] = ST.sizes[w.kind] || [360, 170], z = +w.scale || 1;
  return { x: (+w.x || 40) / ST.dpi, y: (+w.y || 40) / ST.dpi, w: bw * z, h: bh * z, z };
}
function region() {      // screen pixels of every widget, for the window's clickable region
  const r = Object.values(slots).map(s => { const b = s.el.getBoundingClientRect(), k = ST.dpi, m = Math.min(b.width, b.height);
    const rad = s.w.shape === 'circle' ? m : s.w.shape === 'squircle' ? m * .38 : (RAD[s.w.shape] || 28) * (+s.w.scale || 1);
    return [b.left * k, b.top * k, b.width * k, b.height * k, rad * k * 2]; });
  API() && API().host_region(r);
}
function src(w) {
  return `widgets.html?host=1&w=${encodeURIComponent(w.kind)}&s=${encodeURIComponent(w.skin || 'glass')}&sh=${encodeURIComponent(w.shape || 'round')}`
    + `&id=${encodeURIComponent(w.id)}&z=${+w.scale || 1}&g=${ST.g}&lang=${ST.lang}`;
}
function place(s) { const b = px(s.w); Object.assign(s.el.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px' }); }

// the API each widget page uses (window.API() in widgets.js), with the widget's own id filled in
window.hostApi = id => new Proxy({}, { get: (_, name) => {
  const api = API(), s = slots[id];
  if (!api) return undefined;
  if (name === 'loaded') return kind => api.loaded(kind, id);
  if (name === 'backdrop') return () => { const b = s.el.getBoundingClientRect(), k = ST.dpi; return api.host_backdrop(b.left * k, b.top * k, b.width * k, b.height * k); };
  if (name === 'set_scale') return (_w, z) => { s.w.scale = z; place(s); region(); setTimeout(() => s.frame.contentWindow.bdRefresh && s.frame.contentWindow.bdRefresh(), 50); return api.set_scale(id, z); };
  if (name === 'remove') return () => { s.el.remove(); delete slots[id]; region(); api.host_log('closed ' + id); return api.remove(id); };
  if (name === 'set_skin') return (_w, v) => { s.w.skin = v; return api.set_skin(id, v); };      // the page already shows it: no reload
  if (name === 'set_shape') return (_w, v) => api.set_shape(id, v);
  if (name === 'config') return undefined;
  return typeof api[name] === 'function' ? (...a) => api[name](...a) : undefined;
} });
// dragging: the widget page reports how far the mouse moved (in page pixels)
window.hostDrag = (id, dx, dy) => { const s = slots[id]; if (!s) return; s.el.classList.add('drag');
  s.w.x = Math.round((+s.w.x || 0) + dx * ST.dpi); s.w.y = Math.round((+s.w.y || 0) + dy * ST.dpi);
  const b = px(s.w), sw = innerWidth, sh = innerHeight;   // keep it on the screen
  if (b.x < -b.w + 40) s.w.x = Math.round((-b.w + 40) * ST.dpi); if (b.x > sw - 40) s.w.x = Math.round((sw - 40) * ST.dpi);
  if (b.y < 0) s.w.y = 0; if (b.y > sh - 40) s.w.y = Math.round((sh - 40) * ST.dpi);
  place(s); };
window.hostDrop = id => { const s = slots[id]; if (!s) return; s.el.classList.remove('drag'); region();
  API().host_move(id, s.w.x, s.w.y); s.frame.contentWindow.bdRefresh && s.frame.contentWindow.bdRefresh(); };

async function sync() {
  const api = API(); if (!api) return;
  let st; try { st = await api.host_state(); } catch (e) { return; }
  const glassChanged = st.g !== ST.g; ST = st;
  const want = {}; (st.widgets || []).forEach(w => want[w.id] = w);
  let changed = false;
  for (const id of Object.keys(slots)) if (!want[id]) { slots[id].el.remove(); delete slots[id]; changed = true; api.host_log('closed ' + id); }
  for (const [id, w] of Object.entries(want)) {
    let s = slots[id];
    if (!s) {
      const el = document.createElement('div'); el.className = 'slot';
      const frame = document.createElement('iframe'); frame.setAttribute('allowtransparency', 'true'); el.appendChild(frame);
      document.body.appendChild(el); s = slots[id] = { el, frame, w: { ...w } }; frame.src = src(w); place(s); changed = true;
      api.host_log(`open ${id} ${Math.round(px(w).w * ST.dpi)}x${Math.round(px(w).h * ST.dpi)}`);
      continue;
    }
    if (w.skin !== s.w.skin || w.shape !== s.w.shape) { s.w = { ...w }; s.frame.src = src(w); }
    if ((+w.scale || 1) !== (+s.w.scale || 1)) { s.w.scale = w.scale; place(s); changed = true;
      api.host_log(`size ${id} ${Math.round(px(s.w).w * ST.dpi)}x${Math.round(px(s.w).h * ST.dpi)}`); }
    if (!s.el.classList.contains('drag') && (w.x !== s.w.x || w.y !== s.w.y)) { s.w.x = w.x; s.w.y = w.y; place(s); changed = true; }
    if (glassChanged) try { s.frame.contentWindow.setGlass(st.g); } catch (e) {}
  }
  if (changed) region();
}
addEventListener('pywebviewready', sync);
setInterval(sync, 1000);
addEventListener('resize', () => { Object.values(slots).forEach(place); region(); });
