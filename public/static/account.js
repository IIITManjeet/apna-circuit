// Sign-in with Google through Supabase, and a person's own past checks. Loads nothing extra unless sign-in is set up.
const account = { db: null, user: null, async token() { return (await this.db?.auth.getSession())?.data.session?.access_token || ''; } };
const saving = { get on() { try { return !!account.user && localStorage.keepChecks === account.user.id; } catch { return false; } }, set on(v) { try { v ? localStorage.keepChecks = account.user.id : delete localStorage.keepChecks; } catch { } } };
// The picture and voice travel with the account. An account without them takes what was chosen here, or Bablu.
async function together() {
  const far = account.user?.user_metadata || {}, here = mine1();
  if (far.avatar || far.voice) keep.set('profile', { ...here, ...(far.avatar && { avatar: far.avatar }), ...(far.voice && { voice: far.voice }) });
  else if (account.user) await account.db.auth.updateUser({ data: here });
  face(); window.onProfile?.();
}
account.ready = (async () => {
  try {
    const { people } = await (await fetch('/api/do')).json(); if (!people) return;
    await new Promise((ok, no) => { const s = el('script'); s.src = '/static/supabase.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
    account.db = supabase.createClient(people.url, people.key, { auth: { flowType: 'pkce' } });
    account.user = (await account.db.auth.getSession()).data.session?.user || null; account.offered = true;
    account.db.auth.onAuthStateChange((_, s) => { const was = account.user?.id; account.user = s?.user || null; if (was !== account.user?.id) setTimeout(() => { paint(); if (account.user) together(); }); });
    if (account.user) together();
    if (account.user && sessionStorage.after) { const to = sessionStorage.after; delete sessionStorage.after; if (to === '/profile') location.replace(to); }
  } catch { account.db = null; } paint();
})();
const signIn = () => { try { sessionStorage.after = location.pathname; } catch { } return account.db.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: location.origin + '/check' } }); };
async function keepCheck(d) {
  if (!saving.on) return; const words = w => { const w1 = w.replace(/…$/, ''), at = d.text.indexOf(w1); return w1 && at >= 0 ? d.cover.slice(at, at + w1.length) : ''; };   // the covered text, never the numbers
  const { error } = await account.db.from('checks').insert({ message: d.cover, level: d.level, signs: d.signs.map(s => ({ sign: s.sign, words: words(s.words) })) }); if (!error) history1();
}
async function history1() {
  const box = $('#past'); if (!account.user) return; const { data, error } = await account.db.from('checks').select('id,at,message,level,signs').order('at', { ascending: false }).limit(50);
  if (error) { box.replaceChildren(el('p', 'src', t({ e: 'Your past checks could not be loaded. Checking still works.', h: 'Purane check load nahi hue. Check phir bhi hoga.' }))); return; }
  box.replaceChildren(...(data.length ? data.map(row => {
    const card = el('div', 'card old ' + row.level), x = el('div', 'txt'), open = el('button', 'plain', t({ e: 'Open', h: 'Kholiye' })), drop = el('button', 'plain', t({ e: 'Delete', h: 'Mitaiye' })), acts = el('div', 'row');
    open.onclick = () => { last = { text: row.message, cover: row.message, level: LEVEL[row.level] ? row.level : 'unsure', signs: row.signs.filter(s => SIGN[s.sign]), paid: false, ai: true, upi: [], care: false, old: true }; show(true); };
    drop.onclick = async () => { drop.disabled = true; const { error } = await account.db.from('checks').delete().eq('id', row.id); error ? drop.disabled = false : history1(); };
    acts.append(open, drop); x.append(el('small', '', `${new Date(row.at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}. ${t(LEVEL[row.level]?.t || LEVEL.unsure.t)}`), el('p', '', row.message.length > 140 ? row.message.slice(0, 140) + '…' : row.message), acts); card.append(x); return card;
  }) : [el('p', 'src', saving.on ? t({ e: 'Nothing saved yet. Your next check will be here.', h: 'Abhi kuch save nahi hai. Agla check yahan dikhega.' }) : t({ e: 'Nothing is being saved.', h: 'Kuch save nahi ho raha.' }))]));
}
let certain = 0;
function paint() {
  const box = $('#account'); if (!box) return; box.hidden = !account.db; if ($('#mine')) $('#mine').hidden = !account.user; if ($('#where')) $('#where').hidden = !!account.user; if (!account.db) return; box.replaceChildren();
  if (!account.user) { const b = el('button', 'plain', t({ e: 'Sign in with Google', h: 'Google se sign in kijiye' })); b.type = 'button'; b.onclick = signIn; box.append(el('p', 'src', $('#prefs') ? t({ e: 'Sign in to keep your picture and voice, and to get 20 free message checks a day.', h: 'Apni tasveer aur awaaz sambhalne, aur roz 20 free check ke liye sign in kijiye.' }) : t({ e: 'Sarvam reads messages in any Indian language. You can type 10 a day. Sign in for 20, and to say them aloud.', h: 'Kisi bhi bhasha ka message Sarvam padhta hai. Roz 10 likh kar check kijiye. Roz 20 ke liye, aur bol kar batane ke liye, sign in kijiye.' })), b); return; }
  const out = el('button', 'plain', t({ e: 'Sign out', h: 'Sign out' })); out.type = 'button'; out.onclick = () => account.db.auth.signOut(); box.append(el('p', 'src', t({ e: 'Signed in as ', h: 'Aap sign in hain: ' }) + (account.user.email || '')), out);
  if (!$('#keep')) return; $('#keep').checked = saving.on; $('#wipe').textContent = t({ e: 'Delete my account and everything in it', h: 'Mera account aur sab kuch mitaiye' }); certain = 0; history1();
}
if ($('#keep')) {
  $('#keep').onchange = e => { saving.on = e.target.checked; history1(); };
  $('#wipe').onclick = async e => {
    if (Date.now() - certain > 6000) { certain = Date.now(); e.target.textContent = t({ e: 'Tap again to delete it all. This cannot be undone.', h: 'Sab mitane ke liye phir dabaiye. Yeh wapas nahi aayega.' }); return; }
    const { error } = await account.db.rpc('delete_me'); if (error) { e.target.textContent = t({ e: 'That did not work. Please try again.', h: 'Nahi hua. Phir koshish kijiye.' }); return; }
    saving.on = false; await account.db.auth.signOut({ scope: 'local' });
  };
}
drawn.push(paint);
