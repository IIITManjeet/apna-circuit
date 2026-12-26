const ASK = [
  { q: { e: 'What are you buying?', h: 'Aap kya khareed rahe hain?' }, yes: { e: 'A right that can gain if NIFTY rises', h: 'Ek haq, jo NIFTY badhe toh fayda de sakta hai' }, no: { e: 'A small share of NIFTY', h: 'NIFTY ka chhota sa share' }, why: { e: 'CE is a call option: a right for a limited time, not a share.', h: 'CE call option hai: thode samay ka haq, share nahi.' } },
  { q: { e: 'What is the most you can lose?', h: 'Sabse zyada kitna doob sakta hai?' }, yes: { e: 'All ₹7,800, plus charges', h: 'Poore ₹7,800, aur charges' }, no: { e: 'Nothing, if I wait long enough', h: 'Kuch nahi, agar main rukoon' }, flip: 1, why: { e: '120 × 65 units = ₹7,800. By expiry, all of it can be gone.', h: '120 × 65 unit = ₹7,800. Expiry tak sab ja sakta hai.' } },
  { q: { e: 'What can hurt you even if NIFTY does not fall?', h: 'NIFTY na gire, tab bhi kya nuksaan kar sakta hai?' }, yes: { e: 'Time passing', h: 'Time ka nikalna' }, no: { e: 'Nothing', h: 'Kuch nahi' }, why: { e: 'Part of the premium is for time, and time runs out.', h: 'Premium ka ek hissa time ka daam hai, aur time khatam hota hai.' } },
];
let known = new Set();
const mood = () => window.world?.set(known.size === 3 ? 'morning' : 'closing', [.9, .6, .3, 0][known.size]);
addEventListener('world', mood);
drawn.push(() => {
  known = new Set(); mood();
  const box = $('#ticket'), head = el('header'); head.append(el('span', '', 'NIFTY CE'), el('span', '', t({ e: '1 lot of 65, at ₹120. An example.', h: '65 ka 1 lot, ₹120 par. Ek misaal.' })));
  const go = el('button', 'go', t({ e: 'BUY is closed', h: 'BUY band hai' })); go.disabled = true; go.onclick = () => { try { localStorage.lang ??= 'en'; } catch { } location.href = '/app'; };
  box.replaceChildren(head, ...ASK.map((a, i) => { const f = el('fieldset'); f.append(el('legend', '', t(a.q))); question(f, a, () => { known.add(i); mood(); const n = 3 - known.size; go.disabled = n > 0; go.textContent = n ? t({ e: `${n} more to understand`, h: `${n} aur samajhna baaki` }) : t({ e: 'You understand it. Practise it now', h: 'Samajh gaye. Ab practice kijiye' }); }); return f; }), go);
});
$('#hundred').append(...Array.from({ length: 100 }, (_, i) => el('i', i % 25 === 7 || i % 25 === 15 || i % 25 === 21 ? 'w' : '')));
const SHELF = [['', { e: 'The basics', h: 'Shuruaat' }, 'option callput lot strike'], ['time', { e: 'Time and news', h: 'Time aur news' }, 'expiry iv'], ['limit', { e: 'Limit the loss', h: 'Loss ki seema' }, 'selling spread orders'], ['safe', { e: 'Protect yourself', h: 'Khud ko bachaiye' }, 'charges mind scams']];
const lessonCard = (id, first) => { const l = LESSONS.find(x => x.id === id), a = el('a', first ? 'card first' : 'card'), f = el('figure'), x = el('div', 'txt'); a.href = '/learn#' + id; figure(id, f, true); x.append(el('h3', done().includes(id) ? 'got' : '', t(l.t))); if (first) x.append(el('b', '', t({ e: 'Start here', h: 'Yahan se shuru kijiye' }))); a.append(f, x); return a; };
drawn.push(() => $('#wall').replaceChildren(lessonCard('ways', true), ...SHELF.map(([c, name, ids]) => { const g = el('div', 'group ' + c), u = el('ul', 'row4'); u.append(...ids.split(' ').map(id => { const li = el('li'); li.append(lessonCard(id)); return li; })); g.append(el('h3', '', t(name)), u); return g; })));
let items = null; const feed = () => {
  if (!items) return;
  $('#feed').replaceChildren(...(items.length ? items.map(x => { const li = el('li'), a = el('a', 'card'); a.href = x.link; a.target = '_blank'; a.rel = 'noopener'; a.append(el('small', '', `${x.from}, ${new Date(x.day + 'T12:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}`), el('span', '', x.title)); li.append(a); return li; }) : [el('li', '', t({ e: 'Headlines could not be loaded. Open sebi.gov.in or rbi.org.in to read them.', h: 'Headlines nahi aa payi. sebi.gov.in ya rbi.org.in par padhiye.' }))]));
}; drawn.push(feed);
fetch('/api/news').then(r => r.json()).then(d => { items = d.items.slice(0, 6); }).catch(() => { items = []; }).finally(feed);
speakLang();
