// Feedback goes straight to the database, which decides what anyone may add or read. Nothing is public until the maker approves it.
let known = null; const people = async () => known ??= (await (await fetch('/api/do')).json()).people || null;      // asked again after a lost connection
async function base(path, body) {
  const p = await people(); if (!p) throw new Error('off');
  const r = await fetch(p.url + '/rest/v1/' + path, { ...limit(), method: body ? 'POST' : 'GET', headers: { apikey: p.key, 'Content-Type': 'application/json' }, ...(body && { body: JSON.stringify(body) }) });
  if (!r.ok) throw new Error('refused'); return r.json();
}
let told = [];
const wall = () => {
  $('#none').hidden = told.length > 0;
  $('#wall').replaceChildren(...told.map(x => {
    const li = el('li', 'card'), b = el('div', 'txt'); b.append(el('small', '', `${x.name || t({ e: 'Someone', h: 'Kisi ne' })}, ${new Date(x.at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}`), el('p', 'msg', x.trouble));
    if (x.wish) b.append(el('p', 'msg', x.wish)); if (x.reply) { const r = el('p', 'reply'); r.append(el('b', '', t({ e: 'What we did: ', h: 'Humne kya kiya: ' })), x.reply); b.append(r); } li.append(b); return li;
  }));
};
base('feedback?select=id,at,trouble,wish,name,reply&order=at.desc&limit=60').then(d => { told = d; wall(); }).catch(() => { $('#none').textContent = t({ e: 'These could not be loaded just now.', h: 'Yeh abhi load nahi ho paaye.' }); delete $('#none').dataset.h; });
drawn.push(wall);
const say = m => { $('#say').textContent = m; };
$('#form').onsubmit = async e => {
  e.preventDefault(); const v = n => document.querySelector(`input[name=${n}]:checked`)?.value, trouble = $('#trouble').value.trim();
  if (trouble.length < 3) { say(t({ e: 'Please write a few words about what did not work.', h: 'Kya theek nahi laga, thoda likhiye.' })); $('#trouble').focus(); return; }
  $('#send').disabled = true; say(t({ e: 'Sending', h: 'Bhej rahe hain' }));
  try {
    if (!await base('rpc/leave_feedback', { clear: v('clear'), trades: v('trades'), trouble, wish: $('#wish').value.trim(), name: $('#name').value.trim(), may_show: $('#may').checked })) throw new Error('full');
    const shown = $('#may').checked; $('#form').reset(); say(shown ? t({ e: 'Thank you. We read it first, then it can appear below.', h: 'Shukriya. Hum pehle padhenge, phir yeh neeche dikh sakta hai.' }) : t({ e: 'Thank you. Only the maker of the app will read it.', h: 'Shukriya. Ise sirf app banane wala padhega.' }));
  } catch (x) { say(x.message === 'full' ? t({ e: 'We got a lot of feedback today. Please try tomorrow.', h: 'Aaj bahut feedback aa gaya. Kal koshish kijiye.' }) : t({ e: 'It was not sent. Your words are still here. Please try again.', h: 'Nahi gaya. Aapki baat yahin hai. Phir koshish kijiye.' })); }
  $('#send').disabled = false; if (document.activeElement === document.body) $('#send').focus({ preventScroll: true });
};
speakLang();
