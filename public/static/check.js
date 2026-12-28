// Check before you pay. The server says which signs were found and in which words. Every explanation is written here.
const SIGN = {
  unlock: { t: { e: 'They want money before you can take yours out', h: 'Paisa nikaalne se pehle aur paisa maangte hain' }, w: { e: 'A real broker does not ask you to pay in more to withdraw. Tax is not collected this way.', h: 'Asli broker paisa nikaalne ke liye aur paisa nahi maangta. Tax aise nahi liya jaata.' }, d: 'पैसा निकालने से पहले और पैसा मांगते हैं। असली ब्रोकर ऐसा नहीं करता।' },
  secret: { t: { e: 'They want your OTP, PIN, password or screen', h: 'OTP, PIN, password ya screen maangte hain' }, w: { e: 'Anyone who has these can empty your account. No bank or broker needs them from you.', h: 'Yeh jiske paas ho, woh account khaali kar sakta hai. Bank ya broker ko inki zaroorat nahi.' }, d: 'ओ टी पी, पिन, पासवर्ड या स्क्रीन मांगते हैं। यह किसी को मत दीजिए।' },
  sure: { t: { e: 'They promise a sure or very high profit', h: 'Pakke ya bahut bade fayde ka vaada karte hain' }, w: { e: 'Nobody can promise a return in the market. SEBI warns against such offers.', h: 'Market mein fayde ka vaada koi nahi kar sakta. SEBI aise offer se bachne ko kehta hai.' }, d: 'पक्के मुनाफ़े का वादा करते हैं। मार्केट में ऐसा वादा कोई नहीं कर सकता।' },
  institution: { t: { e: 'They offer a special institutional or IPO account', h: 'Khaas institutional ya IPO account dete hain' }, w: { e: 'SEBI says there is no “institutional account” for people like us, and the FPI route is closed to Indian residents, with few exceptions.', h: 'SEBI ke mutabik aam logon ke liye “institutional account” hota hi nahi. FPI ka raasta bhi, kuch hi apvaad chhod kar, bharat mein rehne walon ke liye nahi hai.' }, d: 'खास इंस्टीट्यूशनल अकाउंट देते हैं। सेबी के मुताबिक, आम लोगों के लिए ऐसा अकाउंट होता ही नहीं।' },
  recover: { t: { e: 'They promise to win back your losses', h: 'Purana loss wapas dilane ka vaada karte hain' }, w: { e: 'SEBI lists this as a warning sign. People who have just lost money are often the target.', h: 'SEBI ne ise khatre ka nishaan bataya hai. Jinka abhi loss hua ho, aksar unhi ko nishana banaya jaata hai.' }, d: 'पुराना लॉस वापस दिलाने का वादा करते हैं। सेबी ने इसे खतरे का निशान बताया है।' },
  handover: { t: { e: 'They want to run your account for you', h: 'Aapka account khud chalana chahte hain' }, w: { e: 'Never give your login to anyone. The loss will be yours, not theirs.', h: 'Apna login kisi ko mat dijiye. Loss aapka hoga, unka nahi.' }, d: 'आपका अकाउंट खुद चलाना चाहते हैं। अपना लॉगिन किसी को मत दीजिए।' },
  person: { t: { e: 'They give you an account or UPI to pay into', h: 'Paisa daalne ke liye account ya UPI dete hain' }, w: { e: 'SEBI warns against paying into accounts of unknown or unregistered people. Check it on SEBI Check first.', h: 'SEBI anjaan ya unregistered logon ke account mein paisa daalne se mana karta hai. Pehle SEBI Check par dekhiye.' }, d: 'पैसा डालने के लिए अपना अकाउंट या यू पी आई देते हैं। पहले सेबी चेक पर देखिए।' },
  app: { t: { e: 'They want you to install an app or open a link', h: 'App ya link kholne ko kehte hain' }, w: { e: 'Fake apps show profits that do not exist. Look for your broker’s app yourself, in the app store.', h: 'Nakli app jhootha fayda dikhate hain. Apne broker ki app khud app store mein dhoondhiye.' }, d: 'ऐप या लिंक खोलने को कहते हैं। नकली ऐप झूठा मुनाफ़ा दिखाते हैं।' },
  proof: { t: { e: 'They show screenshots or a SEBI name as proof', h: 'Screenshot ya SEBI ka naam saboot ki tarah dikhate hain' }, w: { e: 'Both are easy to fake. Search the name yourself on SEBI’s site.', h: 'Dono nakli banana aasaan hai. Naam khud SEBI ki site par dhoondhiye.' }, d: 'स्क्रीनशॉट या सेबी का नाम सबूत की तरह दिखाते हैं। दोनों नकली हो सकते हैं।' },
  group: { t: { e: 'They call you to a private group or give free tips', h: 'Private group mein bulate hain ya free tips dete hain' }, w: { e: 'SEBI warns about groups like this on WhatsApp and Telegram. The others in the group may be part of it.', h: 'SEBI WhatsApp aur Telegram ke aise group se saavdhaan karta hai. Group ke baaki log bhi unke ho sakte hain.' }, d: 'प्राइवेट ग्रुप में बुलाते हैं। सेबी ऐसे ग्रुप से सावधान करता है।' },
  hurry: { t: { e: 'They rush or frighten you, or ask you to keep it quiet', h: 'Jaldi karate ya darate hain, ya chhupane ko kehte hain' }, w: { e: 'Fear and hurry stop you from thinking. No police or bank arrests or fines anyone on a call. Cut the call, and ring the number you already know.', h: 'Darr aur jaldi mein soch nahi paate. Police ya bank call par kisi ko arrest ya fine nahi karte. Call kaatiye, aur jo number aap jaante hain us par baat kijiye.' }, d: 'जल्दी कराते या डराते हैं। call काटिए, और जो नंबर आप जानते हैं, उस पर बात कीजिए।' },
};
const LEVEL = {
  stop: { t: { e: 'Do not pay from this message', h: 'Is message se paisa mat bhejiye' }, d: 'इस मैसेज से पैसा मत भेजिए।' },
  slow: { t: { e: 'Wait. Check first', h: 'Rukiye. Pehle check kijiye' }, d: 'रुकिए। पहले चेक कीजिए।' },
  unsure: { t: { e: 'We could not check this properly', h: 'Hum ise theek se check nahi kar paaye' }, d: 'हम इसे ठीक से चेक नहीं कर पाए। तब तक पैसा मत भेजिए।' },
  none: { t: { e: 'No known sign found. That does not make it safe', h: 'Koi jaana hua nishaan nahi mila. Iska matlab yeh nahi ki yeh safe hai' }, d: 'कोई जाना हुआ निशान नहीं मिला। इसका मतलब यह नहीं कि यह सुरक्षित है।' },
};
const NEED = {
  signin: { e: 'Today’s free checks are used up. Sign in below for 20 a day.', h: 'Aaj ke free check khatam. Roz 20 check ke liye neeche sign in kijiye.' }, tomorrow: { e: 'Your free checks for today are used up. Ask someone you trust before you pay.', h: 'Aaj ke free check khatam. Paisa dene se pehle kisi apne se poochhiye.' },
  key: { e: 'Try again later, or ask someone you trust.', h: 'Baad mein phir koshish kijiye, ya kisi apne se poochhiye.' }, later: { e: 'Try again later, or ask someone you trust.', h: 'Baad mein phir koshish kijiye, ya kisi apne se poochhiye.' },
};
const SAMPLE = { e: 'Sir, join our VIP Telegram group. Guaranteed 5% daily profit from our institutional account. Only 3 seats left today. Your balance is ₹4,20,000. To withdraw, first deposit 18% tax to star.trade@okbank', h: 'Sir hamare VIP Telegram group se judiye. Institutional account se roz 5% guaranteed profit. Sirf 3 seat baaki hain. Aapka balance ₹4,20,000 hai. Withdraw karne ke liye pehle 18% tax star.trade@okbank par jama karein' };
const link = (e, h, url) => { const a = el('a', '', t({ e, h })); a.href = url; a.target = '_blank'; a.rel = 'noopener'; return a; };
const tell = m => { $('#say').textContent = m || ''; };
function help(open) { $('#help').hidden = !open; $('#paid').setAttribute('aria-expanded', open); if (open) { $('#help h2').focus({ preventScroll: true }); $('#help').scrollIntoView({ block: 'start' }); } }
$('#paid').onclick = () => help($('#help').hidden);
// The message itself, with the signs marked in it.
function marked(text, signs) {
  const p = el('p', 'msg'), low = text.toLowerCase(), cuts = signs.filter(s => s.words).map(s => { const m = low.match(new RegExp(s.words.replace(/…$/, '').toLowerCase().trim().split(/\s+/).map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+'))); return m ? [m.index, m.index + m[0].length] : [-1, -1]; }).filter(c => c[0] >= 0).sort((a, b) => a[0] - b[0]); let at = 0;
  for (const [a, b] of cuts) { if (b <= at) continue; p.append(text.slice(at, Math.max(at, a)), el('mark', '', text.slice(Math.max(at, a), b))); at = b; } p.append(text.slice(at)); return p;
}
let last = null, talking = false;
const hush = () => { window.speechSynthesis?.cancel(); talking = false; };
function aloud(d, b) {
  if (talking) { hush(); b.textContent = t({ e: 'Listen', h: 'Suniye' }); return; } hush();
  const say = english ? [t(LEVEL[d.level].t), ...d.signs.map(s => `${t(SIGN[s.sign].t)}. ${t(SIGN[s.sign].w)}`)] : [LEVEL[d.level].d, ...d.signs.map(s => SIGN[s.sign].d)], all = say.map(x => { const u = new SpeechSynthesisUtterance(x); u.lang = english ? 'en-IN' : 'hi-IN'; return u; });
  talking = true; b.textContent = t({ e: 'Stop', h: 'Rokiye' }); all.at(-1).onend = () => { talking = false; b.textContent = t({ e: 'Listen', h: 'Suniye' }); }; all.forEach(u => speechSynthesis.speak(u));
}
function show(move) {
  const box = $('#found'); box.replaceChildren(); if (!last) return; const d = last, n = d.signs.length;
  if (d.care) { const c = el('div', 'card care1'), x = el('div', 'txt'), p = el('p', '', t({ e: 'You are not alone. Please talk to someone close to you now, or call Tele-MANAS: ', h: 'Aap akele nahi hain. Kisi apne se abhi baat kijiye, ya Tele-MANAS par call kijiye: ' })), a = el('a', '', '14416'); a.href = 'tel:14416'; p.append(a); x.append(p); c.append(x); box.append(c); }
  const top = el('div', 'verdict ' + d.level), h = el('h2', '', t(LEVEL[d.level].t)); h.tabIndex = -1; top.append(h);
  if (n) top.append(el('p', '', t(n === 1 ? { e: '1 known sign of fraud is in this message.', h: 'Is message mein fraud ka 1 jaana hua nishaan hai.' } : { e: `${n} known signs of fraud are in this message.`, h: `Is message mein fraud ke ${n} jaane hue nishaan hain.` })));
  else if (d.level === 'unsure') top.append(el('p', '', t({ e: 'Sarvam did not read this message, and our simple rules miss most scams. Do not pay on this result. ', h: 'Sarvam ne yeh message nahi padha, aur hamare simple niyam zyadatar fraud chhod dete hain. Is result par paisa mat dijiye. ' }) + t(NEED[d.need] || NEED.later)));
  else top.append(el('p', '', t({ e: 'New tricks keep appearing. Before paying anyone, check them on SEBI Check.', h: 'Naye tareeke aate rehte hain. Kisi ko paisa dene se pehle SEBI Check par dekhiye.' })));
  if (d.cut) top.append(el('p', '', t({ e: 'This screenshot has a lot of text. We read the start and the end, not the middle. Check the middle too.', h: 'Is screenshot mein bahut text hai. Humne shuru aur aakhri hissa padha, beech ka nahi. Beech ka bhi check kijiye.' })));
  const row = el('div', 'row'); if (window.speechSynthesis) { const b = el('button', 'plain', t({ e: 'Listen', h: 'Suniye' })); b.type = 'button'; b.onclick = () => aloud(d, b); row.append(b); }
  if (d.text) { const b = el('button', 'plain', t({ e: 'Show this to someone I trust', h: 'Kisi apne ko dikhaiye' })); b.type = 'button'; b.onclick = async () => { const text = `${t({ e: 'I got this message. Can you look before I pay?', h: 'Mujhe yeh message aaya hai. Paisa dene se pehle ek baar dekh loge?' })}\n\n“${d.text}”\n\n${d.signs.map(s => '- ' + t(SIGN[s.sign].t)).join('\n')}\n${location.origin}/check`; try { if (navigator.share) await navigator.share({ text }); else { await navigator.clipboard.writeText(text); tell(''); b.textContent = t({ e: 'Copied. Paste it in a chat', h: 'Copy ho gaya. Chat mein paste kijiye' }); } } catch { } }; row.append(b); }
  top.append(row); box.append(top);
  if (n) { const m = el('div', 'card'), x = el('div', 'txt'); x.append(el('small', '', t({ e: 'The message', h: 'Message' })), marked(d.text, d.signs)); m.append(x); box.append(m); }
  if (n) { const ul = el('ul', 'signs'); ul.append(...d.signs.map(s => { const li = el('li', 'card'), x = el('div', 'txt'); x.append(el('h3', '', t(SIGN[s.sign].t)), s.words ? el('p', 'quote', '“' + s.words + '”') : '', el('p', '', t(SIGN[s.sign].w))); li.append(x); return li; })); box.append(ul); }
  const next = el('div', 'card'), x = el('div', 'txt'), ol = el('ol'); x.append(el('h3', '', t({ e: 'Before you pay anyone', h: 'Kisi ko bhi paisa dene se pehle' })));
  for (const u of d.upi) ol.append(el('li', '', u.valid ? t({ e: `${u.id} looks like the kind of ID that registered brokers and funds use. We have not verified it. Confirm it on SEBI Check.`, h: `${u.id} registered broker ya fund ke ID jaisa dikhta hai. Humne ise verify nahi kiya. SEBI Check par dekh lijiye.` }) : t({ e: `${u.id} has no “@valid” in it. SEBI-registered brokers and funds collect money on UPI IDs that have it.`, h: `${u.id} mein “@valid” nahi hai. SEBI registered broker aur fund ke UPI ID mein yeh hota hai.` })));
  ol.prepend(el('li', '', t({ e: 'If it says it is your bank or broker, close it. Open their app yourself and look there.', h: 'Agar woh khud ko aapka bank ya broker batata hai, toh ise band kijiye. Unki app khud kholiye aur wahan dekhiye.' })));
  const a = el('li'), b = el('li'); a.append(t({ e: 'Type the UPI ID or bank account into ', h: 'UPI ID ya bank account yahan daal kar dekhiye: ' }), link('SEBI Check', 'SEBI Check', 'https://siportal.sebi.gov.in/intermediary/sebi-check'), '.'); b.textContent = t({ e: 'Wait one day, and ask one person you trust.', h: 'Ek din rukiye, aur kisi ek apne se poochhiye.' }); ol.append(a, b); x.append(ol); next.append(x); box.append(next);
  const src = el('p', 'src'); src.append(t(d.ai ? { e: 'Checked by fixed rules and Sarvam Prism. Both can miss things. The signs come from ', h: 'Tay niyam aur Sarvam Prism se check hua. Dono se galti ho sakti hai. Yeh nishaan ' } : { e: 'Checked by fixed rules only, which miss most scams. The signs come from ', h: 'Sirf tay niyam se check hua, jo zyadatar fraud chhod dete hain. Yeh nishaan ' }), link('SEBI’s warnings', 'SEBI ki chetavaniyon', 'https://www.sebi.gov.in/sebi_data/attachdocs/may-2025/1746621138080.pdf'), t({ e: ' and other common tricks.', h: ' aur aam fraud tareekon se liye gaye hain.' })); box.append(src); if (d.work) box.append(work(d.work, { vision: { e: 'Sarvam Vision read the picture', h: 'Sarvam Vision ne photo padhi' }, saaras: { e: 'Saaras heard you', h: 'Saaras ne suna' }, prism: { e: 'Prism judged eleven signs', h: 'Prism ne gyarah nishaan jaanche' } }));
  if (move) { h.focus({ preventScroll: true }); top.scrollIntoView({ block: 'start' }); }
}
drawn.push(() => { hush(); show(); $('#text').placeholder = english ? 'Paste the message here' : $('#text').dataset.ph; if ($('#mic').classList.contains('rec')) $('#mic').textContent = t({ e: 'Done speaking', h: 'Ho gaya' }); });
// What the server says when it cannot check, in English.
const ENGLISH = {
  'Yeh photo khul nahi payi. Doosra screenshot lijiye.': 'That picture could not be opened. Try another screenshot.', 'Aaj ke free screenshot khatam. Message likh kar check kijiye.': 'Today’s free screenshots are used up. Type the message instead.',
  'Yeh 2,000 akshar se lamba hai. Do hisson mein check kijiye.': 'This is longer than 2,000 letters. Check it in two parts.',
  'Is photo mein shabd nahi mile. Message likhiye.': 'No words were found in that picture. Type the message instead.', 'Bol kar check karne ke liye pehle sign in kijiye. Ya message likhiye.': 'Sign in below to say it aloud, or type the message.',
  'Abhi awaaz nahi sun paaye. Message likhiye.': 'We could not listen just now. Type the message instead.', 'Kuch sunai nahi diya. Message likhiye ya paste kijiye.': 'We heard nothing. Type or paste the message.',
  'Awaaz samajh nahi aayi. Phir se boliye ya likhiye.': 'We could not read that. Try again, or type the message.', 'Recording bahut badi hai.': 'That file is too big.', 'Kuch gadbad hui.': 'Something went wrong. Until it works, do not pay.',
};
const seen = new Map();                                          // checked already on this page: no request at all
// Typed words were sent while the microphone was still on: that recording is dropped, so it cannot replace the answer.
let rec = null, skip = false; const quit = () => { if (rec) { skip = true; rec.stop(); } };
async function send(body) { if (!body.audio) quit();
  if (body.text && seen.has(body.text)) { last = seen.get(body.text); tell(''); show(true); return; }
  if (!$('#help').hidden) help(false); const typed = $('#text').value; last = null; show();                                         // an old result must never stand under a new message
  const b = [$('#go'), $('#mic'), $('#shot'), $('#try')]; b.forEach(x => x.disabled = true); hush(); tell(t(body.image ? { e: 'Reading the screenshot. This takes about three seconds.', h: 'Screenshot padh rahe hain. Kareeb teen second lagenge.' } : { e: 'Reading the message', h: 'Message padh rahe hain' }));
  try {
    let key = ''; try { key = sessionStorage.sarvamKey || ''; } catch { } const pass = await account.token();
    const r = await fetch('/api/do', { ...limit(), method: 'POST', headers: { 'Content-Type': 'application/json', ...(key && { 'X-Sarvam-Key': key }), ...(pass && { Authorization: 'Bearer ' + pass }) }, body: JSON.stringify({ do: '/api/check', ...body }) });
    const d = await r.json().catch(() => ({ error: t({ e: 'The server did not answer. Until it does, do not pay.', h: 'Server ne jawab nahi diya. Tab tak paisa mat dijiye.' }) })); if (!r.ok || !d.result) throw new Error(d.error);
    if (body.text && $('#text').value !== typed) return tell(t({ e: 'The message changed. Check it again.', h: 'Message badal gaya. Phir se check kijiye.' }));      // never an old answer over new words
    last = { ...d.result, work: d.work }; if (last.ai) { seen.set(last.text, last); keepCheck(last); } $('#text').value = last.text; tell(''); show(true); if (last.paid) help(true);
  } catch (e) { tell(lost(e) ? t({ e: 'We could not connect. Until this works, do not pay.', h: 'Connect nahi ho paaya. Tab tak paisa mat dijiye.' }) : english ? ENGLISH[e.message] || e.message : e.message); } finally { const lostFocus = document.activeElement === document.body; b.forEach(x => x.disabled = false); if (lostFocus) $('#go').focus({ preventScroll: true }); }
}
const LONG = 2000;                                               // what the server reads. A longer one is never cut quietly: the end may hold the demand for money
$('#text').addEventListener('input', () => { if (last && $('#text').value.trim() !== last.text) { last = null; hush(); show(); } tell($('#text').value.trim().length > LONG ? TOO() : ''); });
const TOO = () => t({ e: 'This is longer than 2,000 letters. Please check it in two parts, and include the end.', h: 'Yeh 2,000 akshar se lamba hai. Ise do hisson mein check kijiye, aur aakhri hissa zaroor daaliye.' });
$('#form').onsubmit = e => { e.preventDefault(); const text = $('#text').value.trim(); if (text.length > LONG) { last = null; show(); tell(TOO()); } else if (text) send({ text }); else { tell(t({ e: 'Paste or say the message first.', h: 'Pehle message paste kijiye ya boliye.' })); $('#text').focus(); } };
// A screenshot is made smaller here, so it is quick to send. The words come back into the box, where they can be corrected.
async function picture(file) { quit();
  if (!file || $('#go').disabled) return;
  try {
    const p = await createImageBitmap(file), k = Math.min(1, 1100 / p.width, 4800 / p.height), c = el('canvas'); c.width = Math.round(p.width * k); c.height = Math.round(p.height * k); const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(p, 0, 0, c.width, c.height);      // a see-through picture would turn black
    let q = .85, d = ''; do { d = c.toDataURL('image/jpeg', q).split(',')[1]; q -= .2; } while (d.length > 2000000 && q > .2); send({ image: d });
  } catch { tell(t({ e: 'That picture could not be opened. Try another screenshot.', h: 'Yeh photo khul nahi payi. Doosra screenshot lijiye.' })); }
}
$('#shot').onclick = () => $('#file').click(); $('#file').onchange = e => { picture(e.target.files[0]); e.target.value = ''; };
$('#text').addEventListener('paste', e => { const f = [...e.clipboardData.files].find(x => x.type.startsWith('image/')); if (f) { e.preventDefault(); picture(f); } });
$('#try').onclick = () => { $('#text').value = t(SAMPLE); send({ text: t(SAMPLE) }); };
let busy = false, heardAll = null; $('#mic').onclick = async () => {
  if (rec) return rec.stop(); if (busy) return; busy = true; hush();
  try {
    const s = await navigator.mediaDevices.getUserMedia({ audio: true }), parts = [], m = new MediaRecorder(s), lim = setTimeout(() => rec?.stop(), 25000);
    m.ondataavailable = e => parts.push(e.data);
    m.onstop = () => { heardAll?.(); clearTimeout(lim); s.getTracks().forEach(x => x.stop()); rec = null; $('#mic').classList.remove('rec'); $('#mic').textContent = t({ e: 'Say it instead', h: 'Bol kar bataiye' }); if (skip) { skip = false; return; } const f = new FileReader(); f.onload = () => send({ audio: f.result.split(',')[1], kind: m.mimeType }); f.readAsDataURL(new Blob(parts, { type: m.mimeType })); };
    rec = m; m.start(); heardAll = window.Ears?.mind($('#mic'), s, () => rec === m && m.stop(), 2500); $('#mic').classList.add('rec'); $('#mic').textContent = t({ e: 'Done speaking', h: 'Ho gaya' });
  } catch (e) { tell(t(e.name === 'NotAllowedError' ? { e: 'The microphone is blocked for this site. Allow it in your browser’s settings, or type instead.', h: 'Is site ke liye mic band hai. Browser ki settings mein allow kijiye, ya likh kar bataiye.' } : { e: 'No microphone found. You can type instead.', h: 'Mic nahi mila. Likh kar bataiye.' })); } finally { busy = false; }
};
speakLang();
