const NEAR = .94;                                             // from 23 marked notes in 7 languages, see tools/bench_notes.py
const read = () => { const n = keep.get('notes', []); return Array.isArray(n) ? n.filter(x => x && typeof x.text === 'string') : []; };
const nums = v => Int8Array.from(atob(v), c => c.charCodeAt(0));
const close = (a, b) => { let d = 0, x = 0, y = 0; for (let i = 0; i < a.length; i++) { d += a[i] * b[i]; x += a[i] * a[i]; y += b[i] * b[i]; } return d / Math.sqrt(x * y); };
// Similar in meaning by vector. Without vectors (typed demo mode), the same kind of mistake counts as similar.
function similar(note, notes) {
  if (note.vector && notes.some(n => n.vector && n.at !== note.at)) { const v = nums(note.vector); return notes.filter(n => n.vector && !n.care && n.at !== note.at).map(n => ({ ...n, near: close(v, nums(n.vector)) })).filter(n => n.near >= NEAR).sort((a, b) => b.near - a.near).slice(0, 3); }
  return notes.filter(n => !n.care && n.at !== note.at && n.kind === note.kind && n.kind !== 'other').slice(-3).reverse();
}
const day = at => new Date(at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
function memo(n, old, del) {
  const m = el('div', old ? 'memo old' : 'memo');
  if (del) { const x = el('button', 'x', t({ e: 'Delete', h: 'Mitaiye' })); x.onclick = () => { if (x.sure && Date.now() - x.sure < 600) return; if (!x.sure) { x.sure = Date.now(); x.textContent = t({ e: 'Tap again to delete', h: 'Mitane ke liye phir dabaiye' }); setTimeout(() => { x.sure = 0; x.textContent = t({ e: 'Delete', h: 'Mitaiye' }); }, 5000); return; } keep.set('notes', read().filter(y => y.at !== n.at)); mine(); const next = $('#list button') || $('#text'); next.focus({ preventScroll: true }); }; m.append(x); }
  if (window.speechSynthesis) { const s = el('button', 'x', t({ e: 'Listen', h: 'Suniye' })); s.onclick = () => { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(n.text); u.lang = /[A-Za-z]/.test(n.text) && english ? 'en-IN' : 'hi-IN'; speechSynthesis.speak(u); }; m.append(s); }
  m.append(el('small', '', `${day(n.at)}. ${t(KINDS[n.kind]?.[0] || KINDS.other[0])}`), '“' + n.text + '”'); return m;
}
function mine() {
  const notes = read(); $('#mine').hidden = !notes.length; const c = {}; notes.forEach(n => c[n.kind] = (c[n.kind] || 0) + 1);
  $('#tally').replaceChildren(...Object.entries(c).sort((a, b) => b[1] - a[1]).map(([k, n]) => { const li = el('li'); li.append(el('span', '', t(KINDS[k]?.[0] || KINDS.other[0])), el('b', '', t(n === 1 ? { e: 'once', h: '1 baar' } : { e: n + ' times', h: n + ' baar' }))); return li; }));
  $('#list').replaceChildren(...[...notes].reverse().map(n => memo(n, false, true)));
}
const SAYS = { 'Kuch gadbad hui.': { e: 'Something went wrong. Your note is still here. Try again.', h: 'Kuch gadbad hui. Aapki note yahin hai. Phir koshish kijiye.' }, 'The server did not answer.': { e: 'The server did not answer. Your note is still here.', h: 'Server ne jawab nahi diya. Aapki note yahin hai.' }, 'Kuch sunai nahi diya. Likh kar bhejiye.': { e: 'We heard nothing. Type it instead.', h: 'Kuch sunai nahi diya. Likh kar bhejiye.' }, 'Awaaz samajh nahi aayi. Phir se boliye ya likhiye.': { e: 'We could not understand that. Say it again, or type it.', h: 'Awaaz samajh nahi aayi. Phir se boliye ya likhiye.' } };
let last = null;
function show() {
  if (!last) return; const { note, find } = last, hits = note.care ? [] : similar(note, read()), box = $('#found'); box.replaceChildren();
  if (hits.length) box.append(el('h2', 'ask', t({ e: 'Yes, this looks like something from before', h: 'Haan, yeh pehle jaisa lag raha hai' })), ...hits.map(n => memo(n, true)));
  else box.append(el('h2', 'ask', find ? t({ e: 'Nothing similar in your notes yet', h: 'Aapki notes mein aisa abhi kuch nahi' }) : t({ e: 'Kept. Nothing similar before this', h: 'Rakh liya. Pehle aisa kuch nahi tha' })));
  if (last.work) box.append(work(last.work, { saaras: { e: 'Saaras heard you', h: 'Saaras ne suna' }, dictate: { e: 'Dictate turned your words into a clean note', h: 'Dictate ne aapki baat se saaf note banaya' }, llm: { e: 'Sarvam-105B named the pattern', h: 'Sarvam-105B ne galti pehchaani' }, gemma: { e: 'EmbeddingGemma made your note comparable', h: 'EmbeddingGemma ne note ko milane layak banaya' }, prism: { e: 'Prism checked for distress', h: 'Prism ne mushkil ke nishaan dekhe' } }));
  const [label, id] = KINDS[note.kind] || KINDS.other, l = LESSONS.find(x => x.id === id);
  if (l && !note.care) { const p = el('p'), a = el('a', '', t(l.t)); a.href = '/learn#' + id; p.append(t({ e: 'This may help: ', h: 'Yeh kaam aa sakta hai: ' }), a); p.style.marginTop = '18px'; box.append(p); }
}
drawn.push(mine, show, () => { $('#text').placeholder = english ? 'After two losses I got angry and took a double lot' : $('#text').dataset.ph; if ($('#mic').classList.contains('rec')) $('#mic').textContent = t({ e: 'Done speaking', h: 'Ho gaya' }); });
const tell = m => { $('#say').textContent = m || ''; };
// Typed words were sent while the microphone was still on: that recording is dropped, so it cannot replace the answer.
let rec = null, skip = false; const quit = () => { if (rec) { skip = true; rec.stop(); } };
async function send(body, find) { if (!body.audio) quit();
  const b = [$('#save'), $('#mic'), $('#find')]; b.forEach(x => x.disabled = true); tell(t({ e: 'Reading your note', h: 'Note padh rahe hain' }));
  try {
    let key = '', state = null; try { key = sessionStorage.sarvamKey || ''; state = sessionStorage.day || null; } catch { }
    const r = await fetch('/api/do', { ...limit(), method: 'POST', headers: { 'Content-Type': 'application/json', ...(key && { 'X-Sarvam-Key': key }) }, body: JSON.stringify({ do: '/api/note', q: find ? { find: '1' } : {}, state, ...body }) });
    const d = await r.json().catch(() => ({ error: 'The server did not answer.' })); if (!r.ok) throw new Error(d.error);
    try { if (state && d.state) sessionStorage.day = d.state; } catch { }
    const { care, ...rest } = d.result, note = { ...rest, ...(care && { care }), at: Date.now() }; $('#careBox').hidden = !care;
    if (!find) { if (!keep.set('notes', [...read(), note].slice(-300))) throw new Error(t({ e: 'This browser did not let us keep the note. Copy it somewhere safe.', h: 'Browser ne note rakhne nahi di. Kahin aur copy kar lijiye.' })); $('#text').value = ''; } else $('#text').value = note.text;
    last = { note: { ...note, care }, find, work: d.work }; tell(''); mine(); show(); const h = care ? $('#careBox') : $('#found h2'); if (h) { h.tabIndex = -1; h.style.outline = 'none'; h.focus({ preventScroll: true }); h.scrollIntoView({ block: 'center' }); }
  } catch (e) { tell(lost(e) ? t({ e: 'We could not connect. Your note is still here. Try again.', h: 'Connect nahi ho paaya. Aapki note yahin hai. Phir koshish kijiye.' }) : SAYS[e.message] ? t(SAYS[e.message]) : e.message);
    if (body.audio) { const r = el('button', 'plain', t({ e: 'Send my recording again', h: 'Meri recording phir bhejiye' })); r.type = 'button'; r.style.marginLeft = '12px'; r.onclick = () => send(body, find); $('#say').append(' ', r); }      // what was said is kept until it goes
  } b.forEach(x => x.disabled = false);
}
const typed = find => { const text = $('#text').value.trim(); if (text) send({ text }, find); else { tell(t({ e: 'Write or say what happened first.', h: 'Pehle likhiye ya boliye kya hua.' })); $('#text').focus(); } };
$('#form').onsubmit = e => { e.preventDefault(); typed(false); }; $('#find').onclick = () => typed(true);
let busy = false, heardAll = null; $('#mic').onclick = async () => {
  if (rec) return rec.stop(); if (busy) return; busy = true;
  try {
    const s = await navigator.mediaDevices.getUserMedia({ audio: true }), parts = [], m = new MediaRecorder(s), lim = setTimeout(() => rec?.stop(), 25000);
    m.ondataavailable = e => parts.push(e.data);
    m.onstop = () => { heardAll?.(); clearTimeout(lim); s.getTracks().forEach(x => x.stop()); rec = null; $('#mic').classList.remove('rec'); speakLang(); if (skip) { skip = false; return; } const f = new FileReader(); f.onload = () => send({ audio: f.result.split(',')[1], kind: m.mimeType }, false); f.readAsDataURL(new Blob(parts, { type: m.mimeType })); };
    rec = m; m.start(); heardAll = window.Ears?.mind($('#mic'), s, () => rec === m && m.stop(), 2500); $('#mic').classList.add('rec'); $('#mic').textContent = t({ e: 'Done speaking', h: 'Ho gaya' });
  } catch (e) { tell(t(e.name === 'NotAllowedError' ? { e: 'The microphone is blocked for this site. Allow it in your browser’s settings, or type instead.', h: 'Is site ke liye mic band hai. Browser ki settings mein allow kijiye, ya likh kar bataiye.' } : { e: 'No microphone found. You can type instead.', h: 'Mic nahi mila. Likh kar bataiye.' })); } finally { busy = false; }
};
$('#out').onclick = () => { const a = el('a'); a.href = URL.createObjectURL(new Blob([read().map(n => `${day(n.at)}\t${KINDS[n.kind]?.[0].e || ''}\t${n.text}`).join('\n')], { type: 'text/plain' })); a.download = 'my-trading-notes.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
let sure = 0; $('#wipe').onclick = e => { if (sure && Date.now() - sure < 600) return; if (!sure) { sure = Date.now(); e.target.textContent = t({ e: 'Tap again to delete everything', h: 'Sab mitane ke liye phir dabaiye' }); setTimeout(() => { if (sure) { sure = 0; speakLang(); } }, 5000); return; } sure = 0; keep.set('notes', []); last = null; $('#found').replaceChildren(); speakLang(); };
speakLang();
