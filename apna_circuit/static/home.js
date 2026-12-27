const ASK = [
  { q: { e: 'What are you buying?', h: 'Aap kya khareed rahe hain?' }, yes: { e: 'A right that can gain if NIFTY rises', h: 'Ek haq, jo NIFTY badhe toh fayda de sakta hai' }, no: { e: 'A small share of NIFTY', h: 'NIFTY ka chhota sa share' }, why: { e: 'CE is a call option: a right for a limited time, not a share.', h: 'CE call option hai: thode samay ka haq, share nahi.' } },
  { q: { e: 'What is the most you can lose?', h: 'Sabse zyada kitna doob sakta hai?' }, yes: { e: 'All ₹7,800, plus charges', h: 'Poore ₹7,800, aur charges' }, no: { e: 'Nothing, if I wait long enough', h: 'Kuch nahi, agar main rukoon' }, flip: 1, why: { e: '120 × 65 units = ₹7,800. By expiry, all of it can be gone.', h: '120 × 65 unit = ₹7,800. Expiry tak sab ja sakta hai.' } },
  { q: { e: 'What can hurt you even if NIFTY does not fall?', h: 'NIFTY na gire, tab bhi kya nuksaan kar sakta hai?' }, yes: { e: 'Time passing', h: 'Time ka nikalna' }, no: { e: 'Nothing', h: 'Kuch nahi' }, why: { e: 'Part of the premium is for time, and time runs out.', h: 'Premium ka ek hissa time ka daam hai, aur time khatam hota hai.' } },
];
// The first thing a stranger sees: the call itself. Picking up shows what it says.
const CALL = [['am', { e: 'You, this morning', h: 'Aap, aaj subah' }, { e: '“If I take two losses, I will stop. Because this is my family’s money.”', h: '“Agar do loss hue, toh trading band. Kyunki yeh ghar ka paisa hai.”' }], ['us', { e: 'The app', h: 'App' }, { e: '“That was you, this morning. What has changed now?”', h: '“Yeh aap hi the, aaj subah. Ab kya badal gaya?”' }],
  ['now', { e: 'You, now', h: 'Aap, abhi' }, { e: '“Just one more trade.”', h: '“Bas ek aur trade.”' }], ['us', { e: 'The app', h: 'App' }, { e: '“This morning, you said: this is my family’s money. Trading is closed for today. See you tomorrow.”', h: '“Aaj subah aapne kaha tha: yeh ghar ka paisa hai. Aaj ke liye trading band hai. Kal milte hain.”' }]];
const STARTS = { en: [0, 5.03, 8.71, 10.62], hi: [0, 4.7, 8.37, 11.1] };                                  // seconds at which each line begins in the recording
let line = -1, voice = null, tick = 0, since = 0;                                // -1: still ringing. 4: the call is over
const quietCall = () => { voice?.pause(); voice = null; clearInterval(tick); };
const showCall = () => {
  const box = $('#ringing'), pic = el('img'), x = el('div', 'txt'), over = line >= CALL.length;
  pic.src = `/static/${over ? 'night' : 'call'}.webp`; pic.width = pic.height = 900; pic.alt = '';
  if (line < 0) {
    const b = el('button', 'go', t({ e: 'Pick up and listen', h: 'Uthaiye aur suniye' })); b.type = 'button'; b.onclick = answerCall;
    x.append(el('small', '', t({ e: 'Example. 11:02 am, after two losses', h: 'Misaal. Subah 11:02, do loss ke baad' })), el('h2', '', t({ e: 'You are calling, from this morning', h: 'Subah wale aap ka call hai' })), b);
  } else {
    x.append(...CALL.slice(0, line + 1).map(([c, who, words]) => { const p = el('p', 'say ' + c); p.append(el('small', '', t(who)), t(words)); return p; }));
    if (over) { const a = el('a', 'go', t({ e: 'Now do it with your own voice', h: 'Ab apni awaaz mein kijiye' })), r = el('button', 'plain', t({ e: 'Listen again', h: 'Phir suniye' })); a.href = '/app'; a.onclick = () => { try { localStorage.lang ??= 'en'; } catch { } }; r.type = 'button'; r.onclick = answerCall; x.append(el('h2', '', t({ e: 'Closed for today', h: 'Aaj ke liye band' })), a, r, el('small', '', t({ e: 'Example voices, made with Sarvam Bulbul. In the app, the first voice is your own.', h: 'Misaal ki awaazein Sarvam Bulbul se bani hain. App mein pehli awaaz aapki apni hogi.' }))); }
    else { const s = el('button', 'plain', t({ e: 'Skip to the end', h: 'Seedha ant tak' })); s.type = 'button'; s.onclick = () => { if (Date.now() - since < 1000) return; quietCall(); line = CALL.length; showCall(); const h = $('#ringing h2'); h.focus({ preventScroll: true }); h.scrollIntoView({ block: 'center' }); }; x.append(s); }
  }
  box.className = line < 0 ? 'ringing' : 'ringing over'; box.replaceChildren(pic, x); const h = $('#ringing h2'); if (h) h.tabIndex = -1;
};
function answerCall() {
  quietCall(); const lang = english ? 'en' : 'hi', at = STARTS[lang], a = voice = new Audio(`/static/call-${lang}.mp3`), began = since = Date.now(); let silent = false; line = 0; showCall(); $('#ringing button').focus({ preventScroll: true });
  const end = () => { if (voice !== a) return; const here = document.activeElement?.closest('#ringing'), r = $('#ringing').getBoundingClientRect(); quietCall(); line = CALL.length; showCall(); if (here) $('#ringing h2').focus({ preventScroll: true }); if (here && r.bottom > 0 && r.top < innerHeight) $('#ringing h2').scrollIntoView({ block: 'center' }); };
  a.onended = end; a.onerror = () => { silent = true; }; a.play().catch(() => { silent = true; });
  tick = setInterval(() => { const now = silent ? (Date.now() - began) / 1000 : a.currentTime, n = at.filter(s => now >= s - .1).length - 1; if (silent && now > at[at.length - 1] + 4) return end(); if (n > line) { line = n; const f = document.activeElement?.closest('#ringing'); showCall(); if (f) $('#ringing button').focus({ preventScroll: true }); } }, 120);
}
drawn.push(() => { quietCall(); if (line >= 0 && line < CALL.length) line = -1; showCall(); });
let known = new Set();
drawn.push(() => {
  known = new Set();
  const box = $('#ticket'), head = el('header'); head.append(el('span', '', 'NIFTY CE'), el('span', '', t({ e: '1 lot of 65, at ₹120. An example.', h: '65 ka 1 lot, ₹120 par. Ek misaal.' })));
  const go = el('button', 'go', t({ e: 'BUY is closed', h: 'BUY band hai' })); go.disabled = true; go.onclick = () => { try { localStorage.lang ??= 'en'; } catch { } location.href = '/app'; };
  box.replaceChildren(head, ...ASK.map((a, i) => { const f = el('fieldset'); f.append(el('legend', '', t(a.q))); question(f, a, () => { known.add(i); const n = 3 - known.size; go.disabled = n > 0; go.textContent = n ? t({ e: `${n} more to understand`, h: `${n} aur samajhna baaki` }) : t({ e: 'You understand it. Practise it now', h: 'Samajh gaye. Ab practice kijiye' }); }); return f; }), go);
});
$('#hundred').append(...Array.from({ length: 100 }, (_, i) => el('i', i % 25 === 7 || i % 25 === 15 || i % 25 === 21 ? 'w' : '')));
const SHELF = [['', { e: 'The basics', h: 'Shuruaat' }, 'option callput lot strike'], ['time', { e: 'Time and news', h: 'Time aur news' }, 'expiry iv'], ['limit', { e: 'Limit the loss', h: 'Loss ki seema' }, 'selling spread orders'], ['safe', { e: 'Protect yourself', h: 'Khud ko bachaiye' }, 'charges mind scams']];
const lessonCard = (id, first) => { const l = LESSONS.find(x => x.id === id), a = el('a', first ? 'card first' : 'card'), f = el('figure'), x = el('div', 'txt'); a.href = '/learn#' + id; figure(id, f, true); x.append(el('h3', done().includes(id) ? 'got' : '', t(l.t))); if (first) x.append(el('b', '', t({ e: 'Start here', h: 'Yahan se shuru kijiye' }))); a.append(f, x); return a; };
drawn.push(() => $('#wall').replaceChildren(lessonCard('ways', true), ...SHELF.map(([c, name, ids]) => { const g = el('div', 'group ' + c), u = el('ul', 'row4'); u.append(...ids.split(' ').map(id => { const li = el('li'); li.append(lessonCard(id)); return li; })); g.append(el('h3', '', t(name)), u); return g; })));
// The language of the call, chosen before anything else. English also turns the page to English; any other shows it in Hinglish.
drawn.push(() => { let now = 'en'; try { now = localStorage.lang || (english ? 'en' : 'hi'); } catch { } all('#tongues button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l === now)); const pick = $(`#tongues [data-l="${now}"]`), own = !['en', 'hi'].includes(now) && pick; $('#tongues').setAttribute('aria-label', t({ e: 'Language of the call', h: 'Call ki bhasha' })); $('#callIn').textContent = own ? t({ e: `Your call will speak ${pick.textContent}. The page stays in English.`, h: `Aapka call ${pick.textContent} mein bolega. Page Hinglish mein rahega.` }) : ''; });
all('#tongues button').forEach(b => { b.onclick = () => { try { if (b.dataset.l !== 'en') localStorage.callLang = b.dataset.l; else if ((localStorage.lang || 'en') !== 'en') localStorage.callLang = localStorage.lang; localStorage.lang = b.dataset.l; } catch { } english = b.dataset.l === 'en'; speakLang(); }; });
drawn.push(() => { const n = done().length, x = left(), box = $('#goon'); box.replaceChildren(); if (!n || !x) return; const p = el('p'), a = el('a', 'link6', t({ e: 'Continue: ', h: 'Aage badhiye: ' }) + t(x.t)); a.href = '/learn#' + x.id; p.append(t({ e: `${n} of ${LESSONS.length} lessons finished. `, h: `${LESSONS.length} mein se ${n} lesson poore. ` }), a); box.append(p); });
let items = null; const feed = () => {
  if (!items) return;
  $('#feed').replaceChildren(...(items.length ? items.map(x => { const li = el('li'), a = el('a', 'card'); a.href = x.link; a.target = '_blank'; a.rel = 'noopener'; a.append(el('small', '', `${x.from}, ${new Date(x.day + 'T12:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}`), el('span', '', x.title)); li.append(a); return li; }) : [el('li', '', t({ e: 'Headlines could not be loaded. Open sebi.gov.in or rbi.org.in to read them.', h: 'Headlines nahi aa payi. sebi.gov.in ya rbi.org.in par padhiye.' }))]));
}; drawn.push(feed);
const news = () => fetch('/api/news').then(r => r.json()).then(d => { items = d.items.slice(0, 6); }).catch(() => { items = []; }).finally(feed);
// The rest of the page stays folded until it is wanted. A link to something inside opens it.
const more = $('#more'); more.addEventListener('toggle', () => { if (more.open && !items) news(); });
const reach = () => { const x = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (x && more.contains(x)) { more.open = true; requestAnimationFrame(() => x.scrollIntoView()); } };
addEventListener('hashchange', reach);
speakLang(); reach();
