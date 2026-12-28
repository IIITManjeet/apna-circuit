// What would your limit have kept? The numbers come from the server's rule engine. This page only shows them.
const LIMIT_SAMPLE = JSON.parse($('#kept').dataset.sample), FULL = !!$('#own');
let got = { ...LIMIT_SAMPLE, sample: true }, pickN = 2;
const money = n => (n < 0 ? '\u2212' : '') + '₹' + Math.abs(n).toLocaleString('en-IN');
const when = d => new Date(d + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
function headline(r) {
  const n = r.of, one = !r.days[0].day, stay = r.all - r.after;
  if (!r.late && r.adds) return [t({ e: 'You added to an open trade after the limit', h: 'Limit ke baad aapne khule trade mein aur khareeda' }), t({ e: 'Your file cannot show how much of the result came from that part, so we do not count it.', h: 'File se pata nahi chalta ki us hisse se kitna aaya ya gaya, isliye usse nahi gina.' })];
  if (!r.late) return [t(r.hit ? { e: 'You stopped at this limit', h: 'Aap is limit par ruk gaye the' } : { e: 'This limit was never reached', h: 'Yeh limit kabhi lagi hi nahi' }), t(r.hit ? { e: 'No trade came after it.', h: 'Uske baad koi trade nahi tha.' } : { e: 'Try a smaller one.', h: 'Chhoti limit dekhiye.' })];
  const where = one || n === 1 ? '' : t({ e: `Trades went on after the limit on ${r.broken} of ${n} days. `, h: `${n} mein se ${r.broken} din limit ke baad bhi trade hue. ` }), all = where ? { e: ' in all', h: ' kul milakar' } : { e: '', h: '' };
  if (r.after < 0) return [money(-r.after), t({ e: `was lost after the limit${all.e}. ${where}Stopping there: ${money(stay)}. Going on: ${money(r.all)}.`, h: `limit ke baad${all.h} gaya. ${where}Wahin rukte toh: ${money(stay)}. Nahi ruke: ${money(r.all)}.` })];
  if (r.after > 0) return [money(r.after), t({ e: `was won after the limit${all.e}. ${where}This time, stopping would have cost you money. One lucky run is not a plan.`, h: `limit ke baad${all.h} kamaya. ${where}Is baar rukne se nuksaan hota. Ek baar ki kismat plan nahi hoti.` })];
  return [money(0), t({ e: `is what came after the limit${all.e}: the wins and losses cancelled out. ${where}`.trim(), h: `Limit ke baad ke trade barabar rahe. ${where}`.trim() })];
}
const LOSSES = n => t({ e: n === 1 ? '1 loss' : `${n} losses`, h: `${n} loss` });
function picker(most, title, again) {
  const f = el('fieldset', 'limits'); f.append(el('legend', '', title));
  for (let n = 1; n <= most; n++) { const l = el('label'), i = el('input'); i.type = 'radio'; i.name = 'n'; i.value = n; i.checked = n === pickN; i.onchange = () => { pickN = n; again(); $(`#kept input[value="${n}"]`).focus({ preventScroll: true }); }; l.append(i, el('span', '', LOSSES(n))); f.append(l); }
  return f;
}
// The day plays out once when it comes into view, and again when asked. Everything is on the page already, so nothing is lost without it.
const STILL = matchMedia('(prefers-reduced-motion:reduce)').matches || !Element.prototype.animate; let counting = 0;
function play() {
  if (STILL) return; const rows = [...document.querySelectorAll('#kept .walk > li')], sum = $('#kept .saved'), big = $('#kept .saved .rupees'), all = Number(big.dataset.all), end = money(all), me = ++counting; let at = 0;
  const come = (x, delay, more = {}) => x.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 380, delay, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'backwards', ...more });
  for (const li of rows) {
    come(li, at);
    if (li.className === 'here6') { li.firstChild.animate(Array.from({ length: 13 }, (_, i) => ({ transform: `rotate(${i % 12 ? (i % 2 ? 9 : -9) : 0}deg)` })), { duration: 1100, delay: at + 300 }); at += 1700; }
    else { if (li.className === 'not') for (const x of li.querySelectorAll('span,b')) x.animate([{ textDecorationColor: 'transparent' }, { textDecorationColor: 'currentColor' }], { duration: 300, delay: at + 350, fill: 'backwards' }); at += 750; }
  }
  come(sum, at); const from = performance.now() + at + 150; big.textContent = money(0);
  const tick = now => { if (me !== counting) return; const k = Math.min(1, Math.max(0, (now - from) / 900)); big.textContent = k < 1 ? money(Math.round(all * (1 - (1 - k) ** 3))) : end; if (k < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick);
}
// The home page: one day, one line where you stop, and the money that stays.
function oneDay() {
  const box = $('#kept'), r = got.by[pickN], stay = r.all - r.after, ol = el('ol', 'walk'); let lost = 0, over = false; box.replaceChildren();
  got.amounts.forEach((x, i) => {
    const li = el('li', over ? 'not' : ''), nth = t({ e: `Trade ${i + 1}`, h: `Trade ${i + 1}` }); li.append(el('span', '', nth), el('b', x < 0 ? 'dn' : 'up', (x > 0 ? '+' : '') + money(x)));
    if (over) li.append(el('small', '', t({ e: 'not taken, you have stopped', h: 'nahi liya, aap ruk chuke hain' }))); ol.append(li);
    if (x < 0 && !over && ++lost >= pickN) { over = true; const stop = el('li', 'here6'), pic = el('img'); pic.src = '/static/call.webp'; pic.alt = ''; pic.width = pic.height = 48; stop.append(pic, el('span', '', t({ e: 'You stop here. Your own voice calls you.', h: 'Aap yahan rukte hain. Aapki apni awaaz ka call aata hai.' }))); ol.append(stop); }
  });
  const sum = el('div', 'saved'), big = el('p', 'rupees', money(Math.max(0, -r.after))), say = r.after < 0 ? t({ e: 'stays with you', h: 'aapke paas bachta hai' }) : t({ e: 'saved. This limit came after the last trade, too late to help.', h: 'bacha. Yeh limit aakhri trade ke baad lagi, tab tak der ho gayi.' }), two = el('dl', 'two6');
  for (const [k, v] of [[{ e: 'If you stop', h: 'Ruke toh' }, stay], [{ e: 'If you go on', h: 'Nahi ruke toh' }, r.all]]) { const d = el('div'); d.append(el('dt', '', t(k)), el('dd', 'dn', money(v))); two.append(d); }
  big.dataset.all = Math.max(0, -r.after); sum.append(big, el('p', '', say), two);
  const again = el('button', 'plain', t({ e: 'Play it again', h: 'Phir se dekhiye' })); again.type = 'button'; again.onclick = play;
  const row = el('div', 'ways0'), a = el('a', 'go', t({ e: 'See this for your own trades', h: 'Apne trade par dekhiye' })), b = el('a', '', t({ e: `Make ${LOSSES(pickN)} my limit today`, h: `Aaj ki limit ${pickN} loss rakhiye` })); a.href = '/limit'; b.href = '/app?real&limit=' + pickN; row.append(a, b, ...(STILL ? [] : [again]));
  box.append(picker(3, t({ e: 'I stop after', h: 'Main rukunga, itne loss ke baad' }), () => { oneDay(); $('#sayKept').textContent = $('#kept .saved').innerText; play(); }), ol, sum, row,
    el('p', 'src', t({ e: 'Before charges. On some days the next trade wins, and stopping costs you. A limit is for the days when it does not.', h: 'Charges se pehle. Kabhi agla trade jeet bhi jaata hai, aur rukne se nuksaan hota hai. Limit un dinon ke liye hai jab aisa nahi hota.' })));
}
function show(move) {
  const box = $('#kept'); box.replaceChildren(); const r = got.by[pickN];
  if (got.sample) box.append(el('p', 'tagline', t({ e: `Made-up example: ${got.trades} trades on ${r.of} days`, h: `Banayi hui misaal: ${r.of} din ke ${got.trades} trade` })));
  const top = el('div', 'verdict ' + (r.after < 0 ? 'stop' : '')), [big, line] = headline(r), h = el('h3', 'rupees', big); h.tabIndex = -1; top.append(h, el('p', '', line)); box.append(top);
  box.append(picker(5, t({ e: 'What if you had stopped after', h: 'Agar aap itne loss ke baad ruk jaate' }), () => { show(); $('#sayKept').textContent = headline(got.by[pickN]).join(' '); }));
  if (got.amounts) box.append(chips(got.amounts)); else box.append(table(r));
  if (got.left_out) box.append(el('p', 'src', t({ e: got.left_out === 1 ? '1 trade was left out: held overnight, or not closed in this file.' : `${got.left_out} trades were left out: held overnight, or not closed in this file.`, h: `${got.left_out} trade nahi gine: raat bhar rakhe the, ya is file mein band nahi hue.` })));
  if (got.hurry?.lost) box.append(rushed(got.hurry));
  const row = el('div', 'ways0'), a = el('a', 'go', t({ e: `Make ${LOSSES(pickN)} my limit for today`, h: `Aaj ki limit ${pickN} loss rakhiye` })); a.href = '/app?real&limit=' + pickN; row.append(a); box.append(row);
  box.append(el('p', 'src', t({ e: 'This looks at the past only, before charges. A trade after the limit can also win, and those are counted here too. It is not advice.', h: 'Yeh sirf beeta hua dekhta hai, charges se pehle. Limit ke baad ka trade jeet bhi sakta hai, aur woh bhi yahan gina hai. Yeh salah nahi hai.' })));
  if (got.work) box.append(work(got.work, { saaras: { e: 'Saaras heard you', h: 'Saaras ne suna' }, llm: { e: 'Sarvam-105B found each result', h: 'Sarvam-105B ne har trade ka result dhoondha' }, mayura: { e: 'Mayura helped with the language', h: 'Mayura ne bhasha samjhi' }, prism: { e: 'Prism looked for signs of distress', h: 'Prism ne mushkil ke nishaan dekhe' } }));
  if (move) { h.focus({ preventScroll: true }); top.scrollIntoView({ block: 'center' }); }
}
// What came of the trades started in a hurry after a loss, next to the rest. Only a file has the times for this.
function rushed(h) {
  const box = el('div', 'daybox rushed'), n = h.fast; box.append(el('h3', '', t({ e: 'Trades you rushed into after a loss', h: 'Loss ke turant baad liye trade' })));
  if (!n) { box.append(el('p', '', t({ e: 'None started within 15 minutes of a losing trade. Good.', h: 'Loss ke 15 minute ke andar koi naya trade nahi liya. Accha hai.' }))); return box; }
  const dl = el('dl', 'two6');
  for (const [k, v, m] of [[{ e: `${n} started within 15 minutes of a loss`, h: `Loss ke 15 minute ke andar: ${n}` }, h.fast_sum], [{ e: `The other ${h.rest}`, h: `Baaki ${h.rest}` }, h.rest_sum]]) { const d = el('div'); d.append(el('dt', '', t(k)), el('dd', v < 0 ? 'dn' : 'up', (v > 0 ? '+' : '') + money(v))); dl.append(d); }
  box.append(dl, el('p', '', h.fast_sum < 0 && h.rest && h.fast_sum / n >= h.rest_sum / h.rest ? t({ e: 'The other trades did no better, so rushing was not the main problem in this file.', h: 'Baaki trade bhi behtar nahi rahe, isliye is file mein jaldbaazi asli wajah nahi thi.' }) : h.fast_sum < 0 ? t({ e: `${h.fast_lost} of these ${n} lost money. Waiting 15 minutes after a loss is a rule you can try.`, h: `In ${n} mein se ${h.fast_lost} mein loss hua. Loss ke baad 15 minute rukna, yeh niyam aazma kar dekhiye.` }) : t({ e: 'In this file, rushing did not cost you money.', h: 'Is file mein jaldbaazi se nuksaan nahi hua.' })));
  if (n < 20) box.append(el('p', 'src', t({ e: 'These are few trades, so this may be chance.', h: 'Trade kam hain, isliye yeh ittefaq bhi ho sakta hai.' })));
  return box;
}
// One day, trade by trade, with the line where the limit fell. Every amount can be corrected.
function chips(list) {
  const wrap = el('div', 'daybox'), ol = el('ol', 'trades'); let lost = 0, over = false;
  wrap.append(el('p', '', t({ e: 'Your trades, in order. Tap an amount to correct it.', h: 'Aapke trade, kram se. Rakam par tap karke theek kijiye.' })));
  list.forEach((x, i) => {
    const li = el('li', over ? 'late' : ''), b = el('button', x < 0 ? 'dn' : 'up', (x > 0 ? '+' : '') + money(x)); b.type = 'button'; b.setAttribute('aria-label', t({ e: `Trade ${i + 1}: ${money(x)}${over ? ', after the limit' : ''}. Correct it`, h: `Trade ${i + 1}: ${money(x)}${over ? ', limit ke baad' : ''}. Theek kijiye` })); b.onclick = () => edit(li, i); li.append(b); ol.append(li);
    if (x < 0 && !over && ++lost >= pickN) { over = true; if (i < list.length - 1) ol.append(el('li', 'cut', t({ e: 'Your limit', h: 'Aapki limit' }))); }
  });
  wrap.append(ol); return wrap;
}
function edit(li, i) {
  const f = el('form', 'fix'), n = el('input'), s = el('button', 'go', t({ e: 'Save', h: 'Theek hai' })), d = el('button', 'plain', t({ e: 'Remove', h: 'Hataiye' })); n.inputMode = 'text'; n.value = got.amounts[i]; n.setAttribute('aria-label', t({ e: 'Amount, with minus for a loss', h: 'Rakam, loss ke liye minus' })); d.type = 'button';
  const save = a => { if (!a.length) { clear(); return; } send({ amounts: a.join(',') }, { said: got.said }); };
  f.onsubmit = e => { e.preventDefault(); const v = Number(n.value.replace(/[₹,\s]/g, '').replace('−', '-')); if (!n.value.trim() || !Number.isInteger(v) || Math.abs(v) > 9999999) { tell(t({ e: 'Write a whole amount, like -600 or 900.', h: 'Poori rakam likhiye, jaise -600 ya 900.' })); n.focus(); return; } save(got.amounts.map((x, k) => k === i ? v : x)); }; d.onclick = () => save(got.amounts.filter((_, k) => k !== i));
  f.append(n, s, d); li.replaceChildren(f); n.focus(); n.select();
}
function table(r) {
  const box = el('div', 'daybox scroll'), tb = el('table'), head = el('tr'); for (const x of [{ e: 'Day', h: 'Din' }, { e: 'Went on', h: 'Jo hua' }, { e: 'Stopped', h: 'Rukte toh' }]) { const th = el('th', '', t(x)); th.scope = 'col'; head.append(th); } const th = el('thead'); th.append(head); tb.append(th); const b = el('tbody');
  for (const d of r.days.slice(-31)) { const tr = el('tr', d.late ? 'late' : ''), c = (n, k) => el('td', n < 0 ? 'dn' : 'up', money(n)); tr.append(el('td', '', when(d.day)), c(d.all), c(d.all - d.after)); if (d.late) tr.firstChild.append(el('small', '', t(d.late === 1 ? { e: '1 trade after the limit', h: 'limit ke baad 1 trade' } : { e: `${d.late} trades after the limit`, h: `limit ke baad ${d.late} trade` }))); b.append(tr); }
  tb.append(b); box.append(tb); if (r.days.length > 31) box.append(el('p', 'src', t({ e: 'The last 31 days are shown. All days are in the total.', h: 'Pichhle 31 din dikhaye hain. Total mein saare din hain.' }))); return box;
}
const tell = m => { if ($('#say')) $('#say').textContent = m || ''; };
const clear = () => { got = { ...LIMIT_SAMPLE, sample: true }; tell(''); show(); };
drawn.push(FULL ? show : oneDay);
if (FULL) {
  const SAYS = { 'Ek din ke 40 trade tak likhiye.': 'Write up to 40 trades for one day.', 'Abhi awaaz aur shabd nahi samajh paaye. Rakam aise likhiye: -600 +900 -1200.': 'We could not read words just now. Write the amounts like this: -600 +900 -1200.', 'Yeh file nahi padhi gayi. Zerodha Console ki tradebook CSV daaliye.': 'This file could not be read. Use the tradebook CSV from Zerodha Console.', 'Yeh file bahut badi hai. Ek mahine ki tradebook daaliye.': 'This file is too big. Use one month of trades.', 'Is file mein ek hi din mein khule aur band hue trade nahi mile.': 'This file has no trade that was opened and closed on the same day.', 'Kuch sunai nahi diya. Phir boliye, ya rakam likhiye.': 'We heard nothing. Say it again, or write the amounts.', 'Rakam poore rupaye mein likhiye, 1 se 99,99,999 tak.': 'Write whole rupees, from 1 to 99,99,999.', 'Awaaz samajh nahi aayi. Phir se boliye ya likhiye.': 'We could not read that. Try again, or write the amounts.', 'Recording bahut badi hai.': 'That is too long.', 'Kuch gadbad hui.': 'Something went wrong. Try again.' };
  const buttons = () => ['#go', '#mic', '#pickfile'].map($);
// Typed words were sent while the microphone was still on: that recording is dropped, so it cannot replace the answer.
let rec = null, skip = false; const quit = () => { if (rec) { skip = true; rec.stop(); } };
  window.send = async (body, more = {}) => { if (!body.audio) quit();
    buttons().forEach(b => b.disabled = true); tell(t(body.csv ? { e: 'Reading the file', h: 'File padh rahe hain' } : { e: 'Working it out', h: 'Hisaab laga rahe hain' }));
    try {
      let key = ''; try { key = sessionStorage.sarvamKey || ''; } catch { }
      const r = await fetch('/api/do', { ...limit(), method: 'POST', headers: { 'Content-Type': 'application/json', ...(key && { 'X-Sarvam-Key': key }) }, body: JSON.stringify({ do: '/api/limit', ...body }) }), d = await r.json().catch(() => ({ error: 'Kuch gadbad hui.' })); if (!r.ok) throw new Error(d.error);
      const x = d.result; $('#careBox').hidden = !x.care; if (x.care) { tell(''); $('#careBox').focus({ preventScroll: true }); $('#careBox').scrollIntoView({ block: 'center' }); return; }
      if (!x.by) { if (!body.amounts) clear(); tell(t({ e: 'We found no clear amount. Say each result, like: 600 lost, then 900 profit.', h: 'Koi saaf rakam nahi mili. Har trade ka result boliye, jaise: 600 gaya, phir 900 ka fayda.' })); return; }
      got = { ...more, ...x, work: d.work }; show(true); tell(x.missing ? t({ e: 'One amount was not clear and is left out. Check the list.', h: 'Ek rakam saaf nahi thi, woh nahi gini. List dekh lijiye.' }) : '');
    } catch (e) { if (!body.amounts && !lost(e)) clear(); tell(lost(e) ? t({ e: 'We could not connect. Try again.', h: 'Connect nahi ho paaya. Phir koshish kijiye.' }) : english ? SAYS[e.message] || e.message : e.message); }
    finally { buttons().forEach(b => b.disabled = false); }
  };
  $('#form').onsubmit = e => { e.preventDefault(); const x = $('#text').value.trim(); if (x) send({ text: x }); else { clear(); tell(t({ e: 'Write or say your trades first.', h: 'Pehle apne trade likhiye ya boliye.' })); $('#text').focus(); } };
  // Only the five columns that are needed leave this device. Order numbers and the rest stay here.
  const cells = l => (l.match(/("([^"]|"")*"|[^,]*)(,|$)/g) || []).map(x => x.replace(/,$/, '').replace(/^"|"$/g, '').replace(/""/g, '"').trim()), NEED = ['symbol', 'trade_type', 'quantity', 'price', 'order_execution_time'];
  const refuse = m => { clear(); tell(m); };                     // an old result must not stay under a file that was not read
  $('#pickfile').onclick = () => $('#file').click();
  $('#file').onchange = async e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; if (f.size > 4e6) return refuse(t({ e: SAYS['Yeh file bahut badi hai. Ek mahine ki tradebook daaliye.'], h: 'Yeh file bahut badi hai. Ek mahine ki tradebook daaliye.' }));
    const rows = (await f.text()).replace(/^\uFEFF/, '').split(/\r?\n/).filter(x => x.trim()).map((x, _, all) => all[0].includes(';') && !all[0].includes(',') ? x.replace(/,/g, '.').replace(/;/g, ',') : x), head = cells(rows[0] || '').map(x => x.toLowerCase()), at = NEED.map(x => head.indexOf(x)); if (at.includes(-1)) return refuse(t({ e: SAYS['Yeh file nahi padhi gayi. Zerodha Console ki tradebook CSV daaliye.'], h: 'Yeh file nahi padhi gayi. Zerodha Console ki tradebook CSV daaliye.' }));
    send({ csv: [NEED.join(','), ...rows.slice(1).map(l => { const c = cells(l); return at.map(i => (c[i] || '').replace(/,/g, '')).join(','); })].join('\n') }); };
  let busy = false, heardAll = null; $('#mic').onclick = async () => {
    if (rec) return rec.stop(); if (busy) return; busy = true;
    try {
      const s = await navigator.mediaDevices.getUserMedia({ audio: true }), kind = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/ogg'].find(k => MediaRecorder.isTypeSupported(k)), parts = []; rec = new MediaRecorder(s, kind ? { mimeType: kind, audioBitsPerSecond: 32000 } : {}); rec.ondataavailable = e => parts.push(e.data);
      const stop = setTimeout(() => rec?.stop(), 25000); rec.onstop = async () => { heardAll?.(); clearTimeout(stop); s.getTracks().forEach(x => x.stop()); const type = rec.mimeType; rec = null; $('#mic').classList.remove('rec'); $('#mic').textContent = t({ e: 'Say them', h: 'Bol kar bataiye' }); const b = new Blob(parts, { type }), no = skip; skip = false; if (no || b.size < 200) return; const u = await new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result); f.readAsDataURL(b); }); send({ audio: u.split(',')[1], kind: type }); };
      rec.start(); heardAll = window.Ears?.mind($('#mic'), s, () => rec?.stop(), 3000); $('#mic').classList.add('rec'); $('#mic').textContent = t({ e: 'Done speaking', h: 'Ho gaya' }); tell(t({ e: 'Listening. For example: 600 lost, then 900 profit, then 1,200 lost.', h: 'Sun rahe hain. Jaise: 600 gaya, phir 900 ka fayda, phir 1,200 gaya.' }));
    } catch (e) { rec = null; tell(e.name === 'NotAllowedError' ? t({ e: 'The microphone is blocked for this site. You can write instead.', h: 'Is site ke liye mic band hai. Aap likh sakte hain.' }) : t({ e: 'No microphone found. You can write instead.', h: 'Mic nahi mila. Aap likh sakte hain.' })); } finally { busy = false; }
  };
  drawn.push(() => { $('#text').placeholder = english ? '600 lost, then 900 profit, then 1,200 lost, then 2,500 lost' : $('#text').dataset.ph; });
}
FULL ? speakLang() : oneDay();
if (!FULL && !STILL && 'IntersectionObserver' in window) { const seen = new IntersectionObserver(x => { if (x.some(e => e.isIntersecting)) { seen.disconnect(); play(); } }, { rootMargin: '0px 0px -25% 0px' }); seen.observe($('#kept')); }
