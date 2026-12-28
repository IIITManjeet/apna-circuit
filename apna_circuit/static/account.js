// Sign-in with Google through Supabase, and a person's own past checks. Loads nothing extra unless sign-in is set up.
const account = { db: null, user: null, async token() { return (await this.db?.auth.getSession())?.data.session?.access_token || ''; } };
const saving = { get on() { try { const me = account.user?.id; return !!me && (localStorage['keep:' + me] === '1' || localStorage.keepChecks === me); } catch { return false; } }, set on(v) { try { const me = account.user.id; if (localStorage.keepChecks === me) delete localStorage.keepChecks; v ? localStorage['keep:' + me] = '1' : delete localStorage['keep:' + me]; } catch { } } };
// The picture and voice belong to the account. Nothing passes from one account to the next, and signing out removes them from this browser.
// What the account holds now, asked from the server: this browser's own copy can be older than another phone's. Null if it cannot be reached, and then nothing is written.
const latest = async () => { const who = account.user?.id; if (!who) return null; try { const { data, error } = await account.db.auth.getUser(); return error || data?.user?.id !== who || account.user?.id !== who ? null : data.user.user_metadata || {}; } catch { return null; } };
const put = data => account.db.auth.updateUser({ data }).catch(() => {});
const list = x => Array.isArray(x) ? x : [];
// Finished lessons from both places. The latest "start again" wins over everything finished before it.
function joinLessons(far, mine = true) {
  const mark = mine ? +keep.get('lessonsReset', 0) || 0 : 0, there = +far.lessonsReset || 0, reset = Math.max(mark, there);
  const all = [...(there === reset ? list(far.lessons) : []), ...(mine && mark === reset ? list(keep.get('lessons', [])) : [])];
  return { lessons: [...new Set(all)].filter(x => /^[a-z]{2,12}$/.test(x)).slice(0, 40), lessonsReset: reset };
}
// Days they stopped and trades they left. Only real days, the latest 120, because this travels inside the sign-in.
const packDays = d => Object.entries(d).filter(([k, v]) => v === 'real' && /^20\d\d-\d\d-\d\d$/.test(k)).map(([k]) => k.slice(2).replaceAll('-', '')).sort().slice(-120);
function joinDays(far, mine = true) {
  const days = { ...(mine ? keep.get('days', {}) : {}) }; for (const x of list(far.days)) if (/^\d{6}$/.test(x)) days[`20${x.slice(0, 2)}-${x.slice(2, 4)}-${x.slice(4)}`] = 'real';
  return { days, skips: Math.max(mine ? +keep.get('skips', 0) || 0 : 0, +far.skips || 0) };
}
const differs = (a, b) => JSON.stringify(a) !== JSON.stringify(b);
const shareDays = async far => {
  far ??= await latest(); if (!far) return; const { days, skips } = joinDays(far), small = packDays(days); keep.set('days', days); keep.set('skips', skips);
  if (differs(small, list(far.days)) || skips !== (+far.skips || 0)) await put({ days: small, skips });
};
const shareLessons = async far => {
  far ??= await latest(); if (!far) return; const all = joinLessons(far); keep.set('lessons', all.lessons); keep.set('lessonsReset', all.lessonsReset);
  if (differs([...all.lessons].sort(), [...list(far.lessons)].sort()) || all.lessonsReset !== (+far.lessonsReset || 0)) await put(all);
};
async function together() {
  const who = account.user?.id, was = JSON.stringify(keep.get('lessons', [])), now = who ? await latest() : null, far = now || account.user?.user_metadata || {}; if (who !== account.user?.id) return;
  // Joined with the account's own, but never with those of the person who used this browser before.
  if (who) {
    const l = joinLessons(far, [null, who].includes(keep.get('lessonsWho', null))), d = joinDays(far, [null, who].includes(keep.get('daysWho', null)));
    keep.set('lessons', l.lessons); keep.set('lessonsReset', l.lessonsReset); keep.set('lessonsWho', who); keep.set('days', d.days); keep.set('skips', d.skips); keep.set('daysWho', who);
    if (now) { await shareLessons(now); await shareDays(now); }
  }
  else if (keep.get('daysWho', null)) for (const k of ['days', 'skips', 'daysWho']) try { delete localStorage[k]; } catch { }
  if (!who && keep.get('lessonsWho', null)) for (const k of ['lessons', 'lessonsWho', 'lessonAt', 'lessonsReset']) try { delete localStorage[k]; } catch { }
  if (who) keep.set('profile', { avatar: far.avatar || 'bablu', voice: far.voice || 'shubh', who }); else try { delete localStorage.profile; } catch { }
  face(); window.onProfile?.(); if (JSON.stringify(keep.get('lessons', [])) !== was) window.onLessons?.();
}
account.ready = (async () => {
  try {
    const { people } = await (await fetch('/api/do')).json(); if (!people) return;
    await new Promise((ok, no) => { const s = el('script'); s.src = '/static/supabase.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
    account.db = supabase.createClient(people.url, people.key, { auth: { flowType: 'pkce' } });
    account.user = (await account.db.auth.getSession()).data.session?.user || null; account.offered = true;
    account.db.auth.onAuthStateChange((_, s) => { const was = account.user?.id; account.user = s?.user || null; if (was && was !== account.user?.id && typeof last !== 'undefined' && $('#found')) { last = null; $('#found').replaceChildren(); $('#past').replaceChildren(); $('#text').value = ''; } if (was !== account.user?.id) setTimeout(() => { paint(); together(); }); });
    together();
    if (account.user && sessionStorage.after) { const to = sessionStorage.after; delete sessionStorage.after; if (to === '/profile') location.replace(to); }
  } catch { account.db = null; } paint();
})();
window.shareLessons = () => { if (account.user) shareLessons(); };
const signIn = () => { try { sessionStorage.after = location.pathname; } catch { } return account.db.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: location.origin + '/check' } }); };
async function keepCheck(d) {
  if (!saving.on) return; const words = w => { const w1 = w.replace(/…$/, ''), at = d.text.indexOf(w1); return w1 && at >= 0 ? d.cover.slice(at, at + w1.length) : ''; };   // the covered text, never the numbers
  const me = account.user.id, code = vault.codes(me)[0]; if (!code) return;
  const message = await vault.seal(code, me, { message: d.cover, level: d.level, signs: d.signs.map(s => ({ sign: s.sign, words: words(s.words) })) });
  const { error } = await account.db.from('checks').insert({ message, level: 'sealed', signs: [] }).then(x => x, e => ({ error: e }));
  if (error) tell(t({ e: 'This check was not saved in your account. The result below is still right.', h: 'Yeh check account mein save nahi hua. Neeche ka nateeja sahi hai.' })); else history1();
}
// Checks saved before locking existed are locked where they are, in one step, so nothing is copied or lost.
let locking = false;
async function lockOld(me, code) {
  if (locking) return false; locking = true; let any = false;
  try {
    const { data } = await account.db.from('checks').select('id,message,level,signs').neq('level', 'sealed').limit(200);
    for (const r of data || []) { const locked = await vault.seal(code, me, { message: r.message, level: r.level, signs: r.signs }), { error } = await account.db.rpc('seal_check', { check_id: r.id, locked }); if (error) break; any = true; }
  } finally { locking = false; } return any;
}
function codeBox(shut) {                                        // shows this phone's private code, and asks for another one if some checks do not open
  const box = $('#code'), me = account.user?.id, mine2 = me ? vault.codes(me) : []; if (!box) return; const typed = $('#codeIn')?.value || ''; box.replaceChildren(); box.hidden = !me || !mine2.length && !shut.length; if (box.hidden) return;
  if (mine2.length) {
    const all = mine2.map(vault.show).join('\n'), b = el('button', 'plain', t({ e: 'Copy the code', h: 'Code copy kijiye' })); b.type = 'button'; b.onclick = async () => { try { await navigator.clipboard.writeText(all); b.textContent = t({ e: 'Copied', h: 'Copy ho gaya' }); } catch { } };
    box.append(el('p', '', t({ e: 'Your saved checks are locked on this device before they are saved. We cannot read them. To open them on another phone, you need this private code:', h: 'Aapke check save hone se pehle isi device par band ho jaate hain. Hum unhe padh nahi sakte. Doosre phone par kholne ke liye yeh private code chahiye:' })), ...mine2.map(c => el('p', 'code', vault.show(c))), b, el('p', 'src', t({ e: 'Keep it somewhere safe. If you lose it and clear this browser, nobody can open these checks, not even us.', h: 'Ise sambhal kar rakhiye. Yeh kho gaya aur browser saaf ho gaya, toh koi bhi in checks ko nahi khol sakta, hum bhi nahi.' })));
  }
  if (!shut.length) return; const n = shut.length;
  const f = el('form', 'write'), i = el('input'), b = el('button', 'go', t({ e: 'Open my checks', h: 'Mere check kholiye' })), say = el('p'), lost = el('button', 'plain', t({ e: 'I lost the code. Delete the locked checks', h: 'Code kho gaya. Band check mita dijiye' })); i.id = 'codeIn'; i.value = typed; i.autocomplete = 'off'; i.spellcheck = false; i.maxLength = 120; i.setAttribute('aria-label', t({ e: 'Private code', h: 'Private code' })); say.setAttribute('role', 'status'); lost.type = 'button';
  f.onsubmit = async e => {
    e.preventDefault(); const c = vault.tidy(i.value); let ok = false; if (vault.good(c)) for (const r of shut) { try { await vault.open(c, me, r.message); ok = true; break; } catch { } }
    if (ok && vault.add(me, c)) history1(); else say.textContent = ok ? t({ e: 'This browser did not let us keep the code.', h: 'Browser ne code rakhne nahi diya.' }) : t({ e: 'That code does not open them. Check it and try again.', h: 'Is code se nahi khule. Dekh kar phir likhiye.' });
  };
  let sure = 0; lost.onclick = async () => { if (Date.now() - sure > 6000) { sure = Date.now(); lost.textContent = t({ e: 'Tap again to delete them. This cannot be undone.', h: 'Mitane ke liye phir dabaiye. Yeh wapas nahi aayenge.' }); return; } const { error } = await account.db.from('checks').delete().in('id', shut.map(r => r.id)); if (error) say.textContent = t({ e: 'That did not work. Please try again.', h: 'Nahi hua. Phir koshish kijiye.' }); else history1(); };
  box.append(el('p', '', t({ e: `${n} saved ${n === 1 ? 'check does' : 'checks do'} not open with ${mine2.length ? 'this code' : 'this phone'}. Type the private code from your other phone.`, h: `${n} save kiye check yahan nahi khulte. Apne doosre phone wala private code likhiye.` }))); f.append(i, b, say, lost); box.append(f);
}
async function history1() {
  const box = $('#past'); if (!account.user) return; const me = account.user.id, { data, error } = await account.db.from('checks').select('id,at,message,level,signs').order('at', { ascending: false }).limit(50);
  if (error) { box.replaceChildren(el('p', 'src', t({ e: 'Your past checks could not be loaded. Checking still works.', h: 'Purane check load nahi hue. Check phir bhi hoga.' }))); return; }
  const rows = [], shut = [];
  for (const r of data) { if (r.level !== 'sealed') { rows.push(r); continue; } const x = await vault.openAny(me, r.message); if (x) rows.push({ ...r, ...x }); else shut.push(r); }
  if (account.user?.id !== me) return; account.shut = shut.length; $('#keep').disabled = false;
  if (saving.on && !vault.codes(me).length) { if (!shut.length && vault.add(me, vault.make())) return history1(); saving.on = false; $('#keep').checked = false; }      // saving was on before codes existed, or the code is on another phone
  const code = vault.codes(me)[0]; if (code && data.some(r => r.level !== 'sealed') && await lockOld(me, code).catch(() => false)) return history1();
  codeBox(shut);
  box.replaceChildren(...(rows.length ? rows.map(row => {
    const card = el('div', 'card old ' + row.level), x = el('div', 'txt'), open = el('button', 'plain', t({ e: 'Open', h: 'Kholiye' })), drop = el('button', 'plain', t({ e: 'Delete', h: 'Mitaiye' })), acts = el('div', 'row');
    open.onclick = () => { last = { text: row.message, cover: row.message, level: LEVEL[row.level] ? row.level : 'unsure', signs: row.signs.filter(s => SIGN[s.sign]), paid: false, ai: true, upi: [], care: false, old: true }; show(true); };
    drop.onclick = async () => { drop.disabled = true; const { error } = await account.db.from('checks').delete().eq('id', row.id); error ? drop.disabled = false : history1(); };
    acts.append(open, drop); x.append(el('small', '', `${new Date(row.at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}. ${t(LEVEL[row.level]?.t || LEVEL.unsure.t)}`), el('p', '', row.message.length > 140 ? row.message.slice(0, 140) + '…' : row.message), acts); card.append(x); return card;
  }) : shut.length ? [] : [el('p', 'src', saving.on ? t({ e: 'Nothing saved yet. Your next check will be here.', h: 'Abhi kuch save nahi hai. Agla check yahan dikhega.' }) : t({ e: 'Nothing is being saved.', h: 'Kuch save nahi ho raha.' }))]));
}
let certain = 0;
function paint() {
  const box = $('#account'); if (!box) return; box.hidden = !account.db; if ($('#mine')) $('#mine').hidden = !account.user; for (const q of ['#prefs', '#mineLink']) if ($(q)) $(q).hidden = !account.user; if ($('#where')) $('#where').hidden = !!account.user; if (!account.db) return; box.replaceChildren();
  if (!account.user) { const b = el('button', 'plain', t({ e: 'Sign in with Google', h: 'Google se sign in kijiye' })); b.type = 'button'; b.onclick = signIn; const kept = el('p', 'src', t({ e: 'Signing in also keeps these with your account, so they follow you to another phone: lessons you finished, the dates you closed a day, and how many trades you left. Not your trades, amounts, promises or recordings.', h: 'Sign in karne par yeh bhi account ke saath rehta hai, taaki doosre phone par mile: poore kiye lesson, kis tareekh ko din band hua, aur kitne trade chhode. Trade, rakam, vaade aur recording nahi.' })); box.append(el('p', 'src', $('#prefs') ? t({ e: 'You also get 20 free message checks a day.', h: 'Saath mein roz 20 message check free milte hain.' }) : t({ e: 'Sarvam reads messages in any Indian language. You can type 10 a day. Sign in for 20, and to say them aloud.', h: 'Kisi bhi Bharatiya bhasha ka message Sarvam padhta hai. Roz 10 likh kar check kijiye. Roz 20 ke liye, aur bol kar batane ke liye, sign in kijiye.' })), b, kept); return; }
  const out = el('button', 'plain', t({ e: 'Sign out', h: 'Sign out' })); out.type = 'button'; out.onclick = async () => { out.disabled = true; await shareDays(); const { error } = await account.db.auth.signOut().catch(error => ({ error })); if (error && account.user) { out.disabled = false; out.textContent = t({ e: 'Not signed out. Check your connection and tap again', h: 'Sign out nahi hua. Internet dekh kar phir dabaiye' }); } }; box.append(el('p', 'src', t({ e: 'Signed in as ', h: 'Aap sign in hain: ' }) + (account.user.email || '')), out, ...(keep.get('notes', []).length ? [el('p', 'src', t({ e: 'Your mistake notes are only in this browser. They stay here after you sign out, until you delete them on the Mistakes page.', h: 'Aapki galtiyon ke note sirf isi browser mein hain. Sign out ke baad bhi yahin rahenge, jab tak aap Galtiyan page par unhe na mitayein.' }))] : []));
  if (!$('#keep')) return; $('#keep').checked = saving.on; $('#keep').disabled = true; $('#wipe').textContent = t({ e: 'Delete my account and everything in it', h: 'Mera account aur sab kuch mitaiye' }); certain = 0; history1();
}
if ($('#keep')) {
  $('#keep').onchange = e => {
    const me = account.user.id, on = e.target.checked;
    if (on && !vault.codes(me).length) {
      if (account.shut) { e.target.checked = false; $('#codeIn')?.focus(); return; }
      if (!vault.add(me, vault.make())) { e.target.checked = false; tell(t({ e: 'This browser does not let us keep a private code, so nothing can be saved.', h: 'Browser private code rakhne nahi deta, isliye kuch save nahi hoga.' })); return; }
    }
    saving.on = on; history1();
  };
  $('#wipe').onclick = async e => {
    if (Date.now() - certain > 6000) { certain = Date.now(); e.target.textContent = t({ e: 'Tap again to delete it all. This cannot be undone.', h: 'Sab mitane ke liye phir dabaiye. Yeh wapas nahi aayega.' }); return; }
    const { error } = await account.db.rpc('delete_me'); if (error) { e.target.textContent = t({ e: 'That did not work. Please try again.', h: 'Nahi hua. Phir koshish kijiye.' }); return; }
    saving.on = false; vault.forget(account.user.id); await account.db.auth.signOut({ scope: 'local' });
  };
}
drawn.push(paint);
