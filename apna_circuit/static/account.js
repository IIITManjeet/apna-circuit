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
  const me = account.user.id, code = vault.read(me); if (!code) return;
  const message = await vault.seal(code, me, { message: d.cover, level: d.level, signs: d.signs.map(s => ({ sign: s.sign, words: words(s.words) })) });
  const { error } = await account.db.from('checks').insert({ message, level: 'sealed', signs: [] }); if (!error) history1();
}
// Checks saved before locking existed are locked now, and the readable copy is deleted.
let locking = false;
async function lockOld(rows, code) {
  if (locking) return; locking = true;
  for (const r of rows.filter(r => r.level !== 'sealed')) {
    const message = await vault.seal(code, account.user.id, { message: r.message, level: r.level, signs: r.signs });
    const { error } = await account.db.from('checks').insert({ message, level: 'sealed', signs: [], at: r.at }); if (!error) await account.db.from('checks').delete().eq('id', r.id);
  }
  locking = false;
}
function codeBox(shut) {                                        // shows the private code, or asks for it on a new phone
  const box = $('#code'), me = account.user?.id, code = me && vault.read(me); if (!box) return; box.replaceChildren(); box.hidden = !me || !code && !shut; if (box.hidden) return;
  const p = el('p', '', shut ? t({ e: `${shut} saved ${shut === 1 ? 'check is' : 'checks are'} locked. Type your private code to open them here.`, h: `${shut} save kiye check band hain. Yahan kholne ke liye apna private code likhiye.` }) : t({ e: 'Your saved checks are locked on this device before they are saved. We cannot read them. To open them on another phone, you need this private code:', h: 'Aapke check save hone se pehle isi device par band ho jaate hain. Hum unhe padh nahi sakte. Doosre phone par kholne ke liye yeh private code chahiye:' })); box.append(p);
  if (!shut) {
    const c = el('p', 'code', vault.show(code)), b = el('button', 'plain', t({ e: 'Copy the code', h: 'Code copy kijiye' })); b.type = 'button'; b.onclick = async () => { try { await navigator.clipboard.writeText(vault.show(code)); b.textContent = t({ e: 'Copied', h: 'Copy ho gaya' }); } catch { } };
    box.append(c, b, el('p', 'src', t({ e: 'Keep it somewhere safe. If you lose it and clear this browser, nobody can open these checks, not even us.', h: 'Ise sambhal kar rakhiye. Yeh kho gaya aur browser saaf ho gaya, toh koi bhi in checks ko nahi khol sakta, hum bhi nahi.' }))); return;
  }
  const f = el('form', 'write'), i = el('input'), b = el('button', 'go', t({ e: 'Open my checks', h: 'Mere check kholiye' })), n = el('p'); i.id = 'codeIn'; i.autocomplete = 'off'; i.spellcheck = false; i.maxLength = 40; i.setAttribute('aria-label', t({ e: 'Private code', h: 'Private code' })); n.setAttribute('role', 'status');
  f.onsubmit = async e => { e.preventDefault(); const c = vault.tidy(i.value), { data } = await account.db.from('checks').select('message').eq('level', 'sealed').limit(1); try { if (!vault.good(c)) throw 0; await vault.open(c, me, data[0].message); vault.write(me, c); history1(); } catch { n.textContent = t({ e: 'That code does not open them. Check it and try again.', h: 'Is code se nahi khule. Dekh kar phir likhiye.' }); } }; f.append(i, b, n); box.append(f);
}
async function history1() {
  const box = $('#past'); if (!account.user) return; const me = account.user.id, { data, error } = await account.db.from('checks').select('id,at,message,level,signs').order('at', { ascending: false }).limit(50);
  if (error) { box.replaceChildren(el('p', 'src', t({ e: 'Your past checks could not be loaded. Checking still works.', h: 'Purane check load nahi hue. Check phir bhi hoga.' }))); return; }
  const code = vault.read(me), rows = []; let shut = 0;
  for (const r of data) { if (r.level !== 'sealed') { rows.push(r); continue; } try { rows.push({ ...r, ...await vault.open(code, me, r.message) }); } catch { shut++; } }
  if (code && data.some(r => r.level !== 'sealed')) lockOld(data, code).catch(() => { });
  if (saving.on && !code) { if (!shut && vault.write(me, vault.make())) return history1(); saving.on = false; $('#keep').checked = false; }      // saving was on before codes existed, or the code is on another phone
  codeBox(shut); account.shut = shut;
  box.replaceChildren(...(rows.length ? rows.map(row => {
    const card = el('div', 'card old ' + row.level), x = el('div', 'txt'), open = el('button', 'plain', t({ e: 'Open', h: 'Kholiye' })), drop = el('button', 'plain', t({ e: 'Delete', h: 'Mitaiye' })), acts = el('div', 'row');
    open.onclick = () => { last = { text: row.message, cover: row.message, level: LEVEL[row.level] ? row.level : 'unsure', signs: row.signs.filter(s => SIGN[s.sign]), paid: false, ai: true, upi: [], care: false, old: true }; show(true); };
    drop.onclick = async () => { drop.disabled = true; const { error } = await account.db.from('checks').delete().eq('id', row.id); error ? drop.disabled = false : history1(); };
    acts.append(open, drop); x.append(el('small', '', `${new Date(row.at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}. ${t(LEVEL[row.level]?.t || LEVEL.unsure.t)}`), el('p', '', row.message.length > 140 ? row.message.slice(0, 140) + '…' : row.message), acts); card.append(x); return card;
  }) : shut ? [] : [el('p', 'src', saving.on ? t({ e: 'Nothing saved yet. Your next check will be here.', h: 'Abhi kuch save nahi hai. Agla check yahan dikhega.' }) : t({ e: 'Nothing is being saved.', h: 'Kuch save nahi ho raha.' }))]));
}
let certain = 0;
function paint() {
  const box = $('#account'); if (!box) return; box.hidden = !account.db; if ($('#mine')) $('#mine').hidden = !account.user; if ($('#where')) $('#where').hidden = !!account.user; if (!account.db) return; box.replaceChildren();
  if (!account.user) { const b = el('button', 'plain', t({ e: 'Sign in with Google', h: 'Google se sign in kijiye' })); b.type = 'button'; b.onclick = signIn; box.append(el('p', 'src', $('#prefs') ? t({ e: 'Sign in to keep your picture and voice, and to get 20 free message checks a day.', h: 'Apni tasveer aur awaaz sambhalne, aur roz 20 free check ke liye sign in kijiye.' }) : t({ e: 'Sarvam reads messages in any Indian language. You can type 10 a day. Sign in for 20, and to say them aloud.', h: 'Kisi bhi Bharatiya bhasha ka message Sarvam padhta hai. Roz 10 likh kar check kijiye. Roz 20 ke liye, aur bol kar batane ke liye, sign in kijiye.' })), b); return; }
  const out = el('button', 'plain', t({ e: 'Sign out', h: 'Sign out' })); out.type = 'button'; out.onclick = () => account.db.auth.signOut(); box.append(el('p', 'src', t({ e: 'Signed in as ', h: 'Aap sign in hain: ' }) + (account.user.email || '')), out);
  if (!$('#keep')) return; $('#keep').checked = saving.on; $('#wipe').textContent = t({ e: 'Delete my account and everything in it', h: 'Mera account aur sab kuch mitaiye' }); certain = 0; history1();
}
if ($('#keep')) {
  $('#keep').onchange = async e => {
    const me = account.user.id, on = e.target.checked;
    if (on && !vault.read(me)) { if (account.shut) { e.target.checked = false; $('#codeIn')?.focus(); return; } if (!vault.write(me, vault.make())) { e.target.checked = false; return; } }
    saving.on = on; history1();
  };
  $('#wipe').onclick = async e => {
    if (Date.now() - certain > 6000) { certain = Date.now(); e.target.textContent = t({ e: 'Tap again to delete it all. This cannot be undone.', h: 'Sab mitane ke liye phir dabaiye. Yeh wapas nahi aayega.' }); return; }
    const { error } = await account.db.rpc('delete_me'); if (error) { e.target.textContent = t({ e: 'That did not work. Please try again.', h: 'Nahi hua. Phir koshish kijiye.' }); return; }
    saving.on = false; vault.write(account.user.id, ''); await account.db.auth.signOut({ scope: 'local' });
  };
}
drawn.push(paint);
