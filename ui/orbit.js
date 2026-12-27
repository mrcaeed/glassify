// Orbit look: every slider becomes a round speedometer dial (drag the needle, scroll, or use the arrow keys).
// The real <input type=range> stays in the page (hidden) so all settings code keeps working unchanged.
(function () {
  const A0 = -130, A1 = 130, R = 46, CX = 60, CY = 58;
  const pt = (a, r) => [CX + r * Math.sin(a * Math.PI / 180), CY - r * Math.cos(a * Math.PI / 180)];
  const arc = (a, b, r) => { const [x0, y0] = pt(a, r), [x1, y1] = pt(b, r); return `M${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${b - a > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`; };
  const all = [];
  function make(inp) {
    if (inp.dataset.gauge) return; inp.dataset.gauge = 1;
    const g = document.createElement('div'); g.className = 'gauge'; g.tabIndex = 0;
    let ticks = '';
    for (let i = 0; i <= 20; i++) { const a = A0 + (A1 - A0) * i / 20, big = i % 5 === 0, [x0, y0] = pt(a, R - 9), [x1, y1] = pt(a, R - (big ? 16 : 12));
      ticks += `<line x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}" class="${big ? 'big' : ''}"/>`; }
    const id = 'gg' + Math.random().toString(36).slice(2, 7);
    g.innerHTML = `<svg viewBox="0 0 120 100"><defs><linearGradient id="${id}" x1="0" x2="1"><stop offset="0" stop-color="var(--accent3, var(--accent))"/><stop offset=".55" stop-color="var(--accent)"/><stop offset="1" stop-color="var(--accent2)"/></linearGradient></defs>
      <path class="track" d="${arc(A0, A1, R)}"/><path class="fill" stroke="url(#${id})" d=""/><g class="ticks">${ticks}</g>
      <g class="needle"><path d="M${CX - 3} ${CY} L${CX} ${CY - R + 13} L${CX + 3} ${CY} Z"/><circle cx="${CX}" cy="${CY}" r="5"/></g></svg>
      <div class="gv"></div><div class="gmin"></div><div class="gmax"></div>`;
    inp.after(g); inp.classList.add('gauged');
    const row = inp.closest('.sliderrow'); if (row) row.classList.add('has-gauge');
    const out = row && row.querySelector('b');
    const smalls = row ? row.querySelectorAll('small') : [];
    g.querySelector('.gmin').textContent = smalls[0] ? smalls[0].textContent : inp.min;
    g.querySelector('.gmax').textContent = smalls[1] ? smalls[1].textContent : inp.max;
    const st = { inp, g, out, last: null };
    const draw = () => {
      const v = +inp.value, lo = +inp.min || 0, hi = +inp.max || 100, f = (v - lo) / (hi - lo || 1), a = A0 + (A1 - A0) * f;
      g.querySelector('.fill').setAttribute('d', f > 0.005 ? arc(A0, a, R) : '');
      g.querySelector('.needle').style.transform = `rotate(${a}deg)`;
      g.querySelector('.gv').textContent = out && out.textContent.trim() ? out.textContent.trim() : v;
      st.last = inp.value + '|' + (out ? out.textContent : '');
    };
    st.draw = draw; all.push(st);
    const setFrom = e => {
      const r = g.getBoundingClientRect(), x = e.clientX - (r.left + r.width * CX / 120), y = e.clientY - (r.top + r.height * CY / 100);
      let a = Math.atan2(x, -y) * 180 / Math.PI; a = Math.max(A0, Math.min(A1, a));
      const lo = +inp.min || 0, hi = +inp.max || 100, step = +inp.step || 1;
      const v = Math.round((lo + (a - A0) / (A1 - A0) * (hi - lo)) / step) * step;
      if (String(v) !== inp.value) { inp.value = v; inp.dispatchEvent(new Event('input', { bubbles: true })); draw(); }
    };
    const nudge = d => { const step = +inp.step || 1; inp.value = Math.max(+inp.min, Math.min(+inp.max, +inp.value + d * step));
      inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); draw(); };
    g.addEventListener('pointerdown', e => { g.setPointerCapture(e.pointerId); g.classList.add('drag'); setFrom(e);
      const mv = ev => setFrom(ev), up = () => { g.classList.remove('drag'); g.removeEventListener('pointermove', mv); g.removeEventListener('pointerup', up);
        inp.dispatchEvent(new Event('change', { bubbles: true })); };
      g.addEventListener('pointermove', mv); g.addEventListener('pointerup', up); });
    g.addEventListener('wheel', e => { e.preventDefault(); nudge(e.deltaY < 0 ? 1 : -1); }, { passive: false });
    g.addEventListener('keydown', e => { if (/Right|Up/.test(e.key)) { e.preventDefault(); nudge(1); } if (/Left|Down/.test(e.key)) { e.preventDefault(); nudge(-1); } });
    draw();
  }
  function scan() { document.querySelectorAll('input[type=range]:not([data-gauge])').forEach(make); }
  // settings code sets values directly (no events): keep the dials in step
  setInterval(() => { all.forEach(s => { if (s.inp.value + '|' + (s.out ? s.out.textContent : '') !== s.last) s.draw(); }); }, 250);
  new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scan); else scan();
})();
