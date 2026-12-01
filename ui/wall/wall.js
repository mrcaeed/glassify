// Shared loop for Glassify animated wallpapers: 30 fps, pauses when a game or full-screen app covers the desktop.
const W = { c: null, x: null, w: 0, h: 0, t: 0, paused: false, draw: null, setup: null, fps: 30 };
function pause(p) { const was = W.paused; W.paused = !!p; if (was && !p) requestAnimationFrame(loop); }
function size() {
  W.w = W.c.width = innerWidth; W.h = W.c.height = innerHeight;       // 1:1 pixels: sharp and light on the GPU
  W.setup && W.setup();
}
let last = 0;
function loop(now) {
  if (W.paused) return;
  requestAnimationFrame(loop);
  if (now - last < 1000 / W.fps - 2) return;
  const dt = Math.min(0.1, (now - last) / 1000 || 0.033); last = now; W.t += dt;
  W.draw(dt);
}
function scene(setup, draw, opts) {
  W.c = document.querySelector('canvas'); W.x = W.c.getContext('2d', { alpha: false });
  W.setup = setup; W.draw = draw; Object.assign(W, opts || {});
  addEventListener('resize', size); size(); requestAnimationFrame(loop);
  // preview mode inside Glassify: smaller and slower is fine
  // preview cards inside Glassify: draw a still picture, move only while the mouse is on the card
  if (new URLSearchParams(location.search).get('preview')) {
    W.fps = 24; setTimeout(() => pause(true), 900);
    addEventListener('message', e => { if (e.data && 'play' in e.data) pause(!e.data.play); });
  }
}
const rnd = (a, b) => a + Math.random() * (b - a);
