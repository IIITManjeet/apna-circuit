// Picture and voice. Kept here at once, and in the account when signed in.
const show = () => { const m = mine1(); for (const k of ['avatar', 'voice']) { const r = document.querySelector(`[name=${k}][value="${m[k]}"]`); if (r) r.checked = true; } };
window.onProfile = show; show();
$('#prefs').onchange = async e => {
  if (!['avatar', 'voice'].includes(e.target.name)) return; const next = { ...mine1(), [e.target.name]: e.target.value }; keep.set('profile', next); face();
  let ok = true; if (account.user) ok = !(await account.db.auth.updateUser({ data: next })).error;
  $('#saved').textContent = ''; setTimeout(() => { $('#saved').textContent = ok ? t({ e: 'Saved', h: 'Save ho gaya' }) : t({ e: 'Saved in this browser. Your account could not be reached.', h: 'Is browser mein save hua. Account tak nahi pahunche.' }); }, 50);
};
let sample = null;
all('[data-hear]').forEach(b => { b.setAttribute('aria-label', `${t({ e: 'Listen to', h: 'Suniye' })} ${b.dataset.hear}`); b.onclick = () => { sample?.pause(); sample = new Audio(`/static/voice-${b.dataset.hear}-${english ? 'en' : 'hi'}.mp3`); sample.play().catch(() => { $('#saved').textContent = t({ e: 'This sample could not be played.', h: 'Yeh sample nahi baj paya.' }); }); }; });
drawn.push(() => all('[data-hear]').forEach(b => b.setAttribute('aria-label', `${t({ e: 'Listen', h: 'Suniye' })}: ${b.dataset.hear}`)));
speakLang();
