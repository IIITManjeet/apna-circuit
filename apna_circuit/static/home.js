// The solid: drag to move the price, slide to let days pass. Until someone touches it, it plays one week by itself.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, days = $('#days'); let touched = calm, began = 0;
const model = surface($('#solid'), m => {
  const v = result(m.price, m.days), d = Math.ceil(m.days - .01); $('#money').textContent = inr(v); $('#money').className = v < 0 ? 'dn' : 'up';
  $('#when').textContent = t({ e: `NIFTY ${num(m.price)}, ${d ? d + (d === 1 ? ' day left' : ' days left') : 'last day'}`, h: `NIFTY ${num(m.price)}, ${d ? d + ' din baaki' : 'aakhri din'}` });
  for (const [id, day] of [['now', 7], ['end', 0]]) { const [x, y] = m.point(OPTION.from + 60, day), e = $('#' + id); e.style.left = Math.max(34, x + (day ? -26 : -74)) + 'px'; e.style.top = y + (day ? -34 : -4) + 'px'; }
});
function place() { const tall = innerWidth <= 900; model.shift = tall ? [0, -.1] : [.4, .02]; model.zoom = tall ? .7 : .9; model.dirty = true; }
if (model) {
  place(); addEventListener('resize', place); if (calm) model.days = 3; model.price = 25060;
  model.step = now => { if (touched) return; began ||= now; const s = (now - began) / 1000 % 13, k = Math.min(1, Math.max(0, (s - 1.2) / 8.5)); model.days = 7 * (1 - k); model.turn = Math.sin((now - began) / 5200) * .1; days.value = model.days; model.dirty = true; };
  days.oninput = () => { touched = true; model.days = +days.value; model.dirty = true; };
  const c = $('#solid'); let from = null; c.onpointerdown = e => { touched = true; from = [e.clientX, model.price]; c.setPointerCapture(e.pointerId); };
  c.onpointermove = e => { if (!from || !e.buttons) return; model.price = Math.max(OPTION.from + 40, Math.min(OPTION.to - 40, from[1] + (e.clientX - from[0]) * (innerWidth <= 900 ? 3.4 : 1.6))); model.dirty = true; };
  drawn.push(() => { model.dirty = true; });
} else { $('.hero').classList.add('flat'); $('.read').hidden = true; $('#now').hidden = $('#end').hidden = true; $('#solid').replaceWith(Object.assign(el('img'), { src: '/static/share.jpg', alt: '', style: 'position:absolute;inset:0;width:100%;height:100%;object-fit:cover' })); }
$('#hundred').append(...Array.from({ length: 100 }, (_, i) => el('i', i >= 88 ? 'w' : '')));
// The promise, heard.
const voice = new Audio(); voice.preload = 'none'; voice.src = '/static/sample-voice.mp3'; let playing = false;
drawRing($('#voice'), () => ({ mode: 'call', used: 1, size: .26, play: playing ? voice.currentTime / (voice.duration || 4.15) : 1 }));
$('#hear').onclick = () => { if (playing) { voice.pause(); return; } voice.currentTime = 0; voice.play().then(() => { playing = true; }).catch(() => { }); }; voice.onended = voice.onpause = () => { playing = false; };
// The map of mistakes, from real vectors.
const TONE = { chase: '#c91d51', no_exit: '#007582', tip: '#f5a30a', time: '#10233a', fomo: '#7a5bc4', too_big: '#e2703a', averaging: '#3a86c8', not_understood: '#8a96a3', too_many: '#5f8f3a' };
let chosen = 1; const spot = ([, , x, y]) => [300 + x * 300, 220 + y * 220];
drawn.push(() => {
  const g = $('#map'); g.replaceChildren(); const kinds = [...new Set(MAP.map(m => m[0]))];
  for (const k of kinds) { const own = MAP.map((m, i) => [m, i]).filter(([m]) => m[0] === k), p = own.map(([m]) => spot(m)), mid = [0, 1].map(q => p.reduce((s, x) => s + x[q], 0) / p.length), on = k === MAP[chosen][0], s = sv('g', { class: on ? 'on' : 'dim' });
    p.forEach(([x, y]) => s.append(L(mid[0], mid[1], x, y))); own.forEach(([, i], j) => { const e = sv('circle', { cx: p[j][0], cy: p[j][1], r: i === chosen ? 19 : 13, fill: TONE[k] || '#8a96a3', tabindex: 0, role: 'button', 'aria-label': MAP[i][1] }); e.onclick = () => { chosen = i; mapAgain(); }; e.onkeydown = v => { if (v.key === 'Enter' || v.key === ' ') { v.preventDefault(); e.onclick(); } }; s.append(e); }); g.append(s); }
  const m = MAP[chosen], other = MAP.find((x, i) => i !== chosen && x[0] === m[0]); $('#quote').replaceChildren(el('small', '', t(KINDS[m[0]][0])), el('p', '', '“' + m[1] + '”'), ...(other ? [el('p', '', '“' + other[1] + '”')] : []));
}); const mapAgain = drawn.at(-1);
drawn.push(() => $('#wall').replaceChildren(...LESSONS.map(l => { const li = el('li'), a = el('a'), f = el('figure'), h = el('h3', done().includes(l.id) ? 'got' : '', t(l.t)); a.href = '/learn#' + l.id; figure(l.id, f, true); a.append(f, h); li.append(a); return li; })));
let items = null; const feed = () => {
  if (!items) return;
  $('#feed').replaceChildren(...(items.length ? items.map(x => { const li = el('li'), a = el('a'); a.href = x.link; a.target = '_blank'; a.rel = 'noopener'; a.append(el('small', '', `${x.from}, ${new Date(x.day + 'T12:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}`), el('span', '', x.title)); li.append(a); return li; }) : [el('li', 'src', t({ e: 'Headlines could not be loaded. Read them at sebi.gov.in and rbi.org.in.', h: 'Headlines nahi aa payi. sebi.gov.in aur rbi.org.in par padhiye.' }))]));
}; drawn.push(feed);
fetch('/api/news').then(r => r.json()).then(d => { items = d.items.slice(0, 6); }).catch(() => { items = []; }).finally(feed);
speakLang();
