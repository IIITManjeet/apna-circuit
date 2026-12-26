// The circuit: an open ring that closes as the limit comes near. On a call it carries the voice.
// Same calls as before: window.world.set(mode, used), mode is morning, day, ring, call, closing or locked.
const VOICE = [0.0, 0.0, 0.62, 0.86, 0.65, 0.27, 0.55, 0.86, 0.79, 0.64, 0.38, 0.26, 0.2, 0.18, 0.68, 0.86, 0.85, 0.84, 0.71, 0.71, 0.68, 0.76, 0.83, 0.93, 0.76, 0.48, 0.12, 0.05, 0.37, 0.57, 0.63, 0.63, 0.66, 0.62, 0.51, 0.29, 0.1, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.58, 0.78, 0.64, 0.71, 0.79, 0.79, 0.59, 0.36, 0.41, 0.73, 0.6, 0.67, 0.53, 0.43, 0.14, 0.41, 0.7, 0.44, 0.61, 0.43, 0.46, 0.35, 0.41, 0.35, 0.28, 0.13, 0.07, 0.0, 0.0, 0.0, 0.0, 0.0, 0.11, 0.58, 0.85, 0.57, 0.29, 0.53, 0.75, 0.77, 0.74, 0.74, 0.79, 0.73, 0.54, 0.27, 0.22, 0.41, 0.66, 0.62, 0.55, 0.19, 0.15, 0.73, 1.0, 0.33, 0.07, 0.63, 0.77, 0.58, 0.24, 0.03, 0.02, 0.52, 0.56, 0.39, 0.24, 0.19, 0.15, 0.09, 0.06, 0.04, 0.01, 0.0, 0.0, 0.0];
function drawRing(canvas, look) {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, c = canvas.getContext('2d'); let shut = .1, noise = 0, hue = 0, seen = true, at = 0, clean = false;
  new IntersectionObserver(e => { seen = e[0].isIntersecting; clean = false; }).observe(canvas); addEventListener('resize', () => clean = false);
  const mix = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);
  function frame(t) {
    const L = look(), q = Math.min(2, devicePixelRatio || 1), w = Math.round(canvas.clientWidth * q), h = Math.round(canvas.clientHeight * q), key = L.mode + L.used + L.play;
    const goal = { morning: .06, day: .06 + .9 * Math.min(1, L.used), ring: 1, call: 1, closing: 1, locked: 1 }[L.mode], loud = L.mode === 'ring' || L.mode === 'call' ? 1 : 0, bad = L.mode === 'locked' ? 0 : L.mode === 'day' ? Math.min(1, L.used * 1.1) : L.mode === 'morning' ? 0 : 1, k = still ? 1 : .07;
    const moving = Math.abs(goal - shut) > .002 || Math.abs(loud - noise) > .002 || Math.abs(bad - hue) > .002 || (loud && !still); if (seen && w && h && (moving || !clean || at !== key)) {
      at = key; clean = !moving; shut += (goal - shut) * k; noise += (loud - noise) * k; hue += (bad - hue) * k; if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      const m = Math.min(w, h), R = m * (look().size || .3), x = w / 2, y = h / 2, css = getComputedStyle(canvas), ink = css.getPropertyValue('--ring').trim() || '#10233a', rail = css.getPropertyValue('--rail').trim() || '#d3dbe2', top = -Math.PI / 2; c.clearRect(0, 0, w, h); c.lineCap = 'round';
      const col = L.mode === 'locked' ? ink : `rgb(${mix([0, 117, 130], [201, 29, 81], hue).map(Math.round)})`; c.lineWidth = m * .02; c.strokeStyle = rail; c.beginPath(); c.arc(x, y, R, 0, 7); c.stroke();
      c.strokeStyle = col; c.lineWidth = m * .034; c.beginPath(); c.arc(x, y, R, top, top + Math.PI * 2 * Math.max(.0001, shut)); c.stroke();
      if (noise > .01) { const n = VOICE.length; c.lineWidth = m * .0082; for (let i = 0; i < n; i++) { const a = top + i / n * Math.PI * 2, live = L.play == null ? .55 + .45 * Math.sin(t / 420 + i * .35) : i / n < L.play ? 1 : .32, l = m * (.014 + .19 * VOICE[i] * live) * noise, r = R + m * .045; c.globalAlpha = L.play == null || i / n < L.play ? 1 : .35; c.beginPath(); c.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); c.lineTo(x + Math.cos(a) * (r + l), y + Math.sin(a) * (r + l)); c.stroke(); } c.globalAlpha = 1; }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
if (document.getElementById('world')) { let L = { mode: 'morning', used: 0 }; window.world = { set(mode, used) { L = { mode, used }; } }; drawRing(document.getElementById('world'), () => ({ ...L, size: ['ring', 'call'].includes(L.mode) ? .25 : .36 })); dispatchEvent(new Event('world')); }
