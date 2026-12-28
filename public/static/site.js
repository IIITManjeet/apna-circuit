// Shared by the landing page, the lessons and the notes. English is in the page; Hinglish is in data-h.
const $ = q => document.querySelector(q), all = q => [...document.querySelectorAll(q)];
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const keep = { get(k, d) { try { return JSON.parse(localStorage[k]) ?? d; } catch { return d; } }, set(k, v) { try { localStorage[k] = JSON.stringify(v); return true; } catch { return false; } } };
// A real trading day ends with the day. Its recording is removed even if that page is never opened again.
try { const day = x => new Date(x).toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' }), was = localStorage['real:date'], drop = () => { for (const k of Object.keys(localStorage)) if (k.startsWith('real:')) delete localStorage[k]; };
  // The phone's own date may be wrong, so the server's is asked before anything is removed.
  if (localStorage['real:day'] && was && was !== day(Date.now())) fetch(location.pathname, { method: 'HEAD', cache: 'no-store' }).then(r => { const now = r.headers.get('date'); if (now && day(now) > was) drop(); }).catch(() => { }); } catch { }
try { for (const k of ['lang', 'callLang']) if (localStorage[k] === 'or') localStorage[k] = 'od'; } catch { }
let english = true; try { english = (localStorage.page || localStorage.lang || 'en') === 'en'; } catch { }
const t = x => typeof x === 'string' ? x : english ? x.e : x.h;
const mine1 = () => { const p = keep.get('profile', {}); return { avatar: 'bablu', voice: 'shubh', ...(p.who && p) }; };      // what this account chose; nothing is anyone's until they sign in
const face = () => { const i = document.querySelector('#me img'); const m = mine1(); if (i) i.src = m.who && /^[a-z-]+$/.test(m.avatar) ? `/static/a-${m.avatar}.svg` : '/static/i-person.svg'; };
face();
// Browsers word a lost connection differently (Safari says "Load failed"), so look at the kind of error, not its words.
const lost = e => e instanceof TypeError || e.name === 'TimeoutError' || e.name === 'AbortError', limit = () => AbortSignal.timeout ? { signal: AbortSignal.timeout(45000) } : {};
// Which Sarvam models did the work just now, from the server's own list.
function work(w, did) { const p = el('p', 'work'); p.append(el('b', '', t({ e: 'Sarvam at work', h: 'Sarvam ka kaam' })), ...Object.keys(did).filter(k => w.models.includes(k)).map(k => el('span', '', t(did[k]))), el('small', '', t({ e: `${w.seconds} seconds`, h: `${w.seconds} second` }))); return p; }
const drawn = [];                                             // things to draw again when the language changes
function speakLang() {
  document.documentElement.lang = english ? 'en' : 'hi-Latn';
  all('[data-h]').forEach(e => { e.dataset.e ??= e.textContent; e.textContent = english ? e.dataset.e : e.dataset.h; });
  $('#tongue').textContent = english ? 'Hinglish' : 'English'; drawn.forEach(f => f());
}
$('#tongue').onclick = () => { english = !english; try { localStorage.page = english ? 'en' : 'hi'; const l = localStorage.lang || 'en'; if (english && l === 'hi') { localStorage.callLang = 'hi'; localStorage.lang = 'en'; } else if (!english && l === 'en') localStorage.lang = localStorage.callLang || 'hi'; } catch { } speakLang(); };      // the language of the call is not lost by looking at the page in English
try { if (localStorage['real:on']) { all('nav a[href="/app"]').forEach(a => { a.href = '/app?real'; a.dataset.e = 'Today'; a.dataset.h = 'Aaj'; }); const b = $('#go1'), c = $('#go2'); if (b) { b.href = '/app?real'; b.dataset.e = 'Open today’s day'; b.dataset.h = 'Aaj ka din kholiye'; c.href = '/app'; c.dataset.e = 'Try it with pretend money'; c.dataset.h = 'Pretend paise se try kijiye'; } } } catch { }        // back to the day they are in
all('a[href^="/app"]').forEach(a => a.addEventListener('click', () => { try { localStorage.lang ??= 'en'; } catch { } }));
// A question with one right answer. A wrong pick explains itself and lets you try again.
function question(box, q, done) {
  const pick = el('div', 'pick'), why = el('p', 'why'); why.setAttribute('role', 'status'); why.hidden = true;
  const list = q.flip ? [[q.no, 0], [q.yes, 1]] : [[q.yes, 1], [q.no, 0]];
  for (const [text, ok] of list) {
    const b = el('button', '', t(text)); b.type = 'button';
    b.onclick = () => { why.hidden = false; why.textContent = (ok ? t({ e: 'Right. ', h: 'Sahi. ' }) : t({ e: 'Not quite. ', h: 'Sahi nahi. ' })) + t(q.why); why.className = ok ? 'why ok' : 'why'; b.className = ok ? 'yes' : 'no'; if (ok) { pick.querySelectorAll('button').forEach(x => { if (x !== b) x.disabled = true; }); b.onclick = null; done?.(); } };
    pick.append(b);
  }
  if (q.solved) { [...pick.children].forEach((b, i) => { b.disabled = !list[i][1]; b.className = list[i][1] ? 'yes' : ''; if (list[i][1]) b.onclick = null; }); why.hidden = false; why.className = 'why ok'; why.textContent = t({ e: 'You got this right before. ', h: 'Yeh aap pehle sahi kar chuke hain. ' }) + t(q.why); }
  box.append(pick, why);
}
