const SPEEDS = [1, 1.25, 1.5, .8]; let reader = null, speed = +keep.get('speed', 1) || 1;
// Reads the lesson aloud with a Sarvam voice made in advance. If that cannot play, the phone's own voice reads it.
function listen(l, parts) {
  const row = el('div', 'listen'), b = el('button', 'go'), f = el('button', 'quiet'), lang = english ? 'en' : 'hi', cuts = window.VOICES?.[l.id + '-' + lang], name = () => { b.textContent = reader ? t({ e: 'Pause', h: 'Rokiye' }) : t({ e: 'Listen to this lesson', h: 'Yeh lesson suniye' }); f.textContent = t({ e: `Speed ${speed}×`, h: `Raftaar ${speed}×` }); };
  b.type = f.type = 'button'; let a = null, at = 0; const mark = i => parts.forEach((p, k) => p[0]?.classList.toggle('now', k === i));
  const stop = () => { reader = null; a?.pause(); window.speechSynthesis?.cancel(); mark(-1); name(); };
  const phone = i => { if (!window.speechSynthesis || i >= parts.length) { at = 0; return stop(); } at = i; mark(i); const u = new SpeechSynthesisUtterance(parts[i][1]); u.lang = english ? 'en-IN' : 'hi-IN'; u.rate = speed; const me = reader; u.onend = () => { if (reader === me) phone(i + 1); }; u.onerror = () => { if (reader === me) stop(); }; speechSynthesis.speak(u); };
  b.onclick = () => {
    if (reader) return stop(); if (navigator.audioSession) navigator.audioSession.type = 'playback'; reader = stop; name(); if (!cuts) return phone(at);
    if (!a) { a = new Audio(`/static/say-${l.id}-${lang}.mp3`); a.ontimeupdate = () => { if (reader === stop) mark(cuts.findLastIndex(x => x <= a.currentTime + .05)); }; a.onended = () => { a.currentTime = 0; stop(); }; }
    a.playbackRate = speed; const me = stop; a.play().catch(() => { if (reader === me) { a = null; phone(0); } });
  };
  f.onclick = () => { speed = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length]; keep.set('speed', speed); if (a) a.playbackRate = speed; name(); }; name(); row.append(b, f); return row;
}
function road() {
  const n = done().length, all = LESSONS.length, p = $('#road'), next = left(), again = el('button', 'quiet', t({ e: 'Start again from lesson 1', h: 'Lesson 1 se phir shuru kijiye' })); again.type = 'button';
  let sure = 0, timer = 0; const plain = again.textContent; again.setAttribute('aria-live', 'polite'); again.onclick = () => { if (!sure) { sure = Date.now(); again.textContent = t({ e: 'Tap again to clear your progress', h: 'Progress mitane ke liye phir dabaiye' }); timer = setTimeout(() => { sure = 0; again.textContent = plain; }, 5000); return; } if (Date.now() - sure < 500) return; clearTimeout(timer); keep.set('lessons', []); keep.set('lessonAt', ''); keep.set('lessonsReset', Date.now()); window.shareLessons?.(); if (location.hash === '#' + LESSONS[0].id) { lesson(); $('#title').focus({ preventScroll: true }); } else location.hash = LESSONS[0].id; };
  p.replaceChildren(el('b', '', n === all ? t({ e: `All ${all} lessons finished`, h: `Saare ${all} lesson poore` }) : t({ e: `${n} of ${all} lessons finished`, h: `${all} mein se ${n} lesson poore` })));
  if (n && n < all && next && next.id !== location.hash.slice(1)) { const a = el('a', '', t({ e: 'Continue: ', h: 'Aage badhiye: ' }) + t(next.t)); a.href = '#' + next.id; p.append(a); }
  if (n === all) { const a = el('a', 'go', t({ e: 'Now practise it', h: 'Ab practice kijiye' })); a.href = '/app'; p.append(a); } if (n) p.append(again);
}
const shelfNow = () => $('#all').replaceChildren(shelf(location.hash.slice(1)));
function lesson() {
  reader?.(); if (!LESSONS.some(l => l.id === location.hash.slice(1))) history.replaceState(null, '', '#' + (left() || LESSONS[0]).id);
  const at = LESSONS.findIndex(l => l.id === location.hash.slice(1)), l = LESSONS[at], box = $('#lesson'), stage = el('div', 'stage'), words = el('div', 'words');
  const steps = () => $('#steps').replaceChildren(...LESSONS.map((x, i) => { const a = el('a', done().includes(x.id) ? 'got' : ''); a.href = '#' + x.id; a.setAttribute('aria-label', t(x.t) + (done().includes(x.id) ? t({ e: ', finished', h: ', ho gaya' }) : '')); a.title = t(x.t); if (i === at) a.setAttribute('aria-current', 'step'); return a; })); steps(); keep.set('lessonAt', l.id); road(); shelfNow();
  Object.assign(state, { s: 25180, put: false, days: 7, news: false, drop: 10, all: false }); const h = el('h1', '', t(l.t)); h.id = 'title'; h.tabIndex = -1; h.style.outline = 'none'; box.replaceChildren(h, stage, words); figure(l.id, stage, false); words.append(...l.p.map(x => el('p', '', t(x))));
  const quiz = el('div', 'quiz'); quiz.append(el('h2', 'ask', t(l.q))); question(quiz, { ...l, solved: done().includes(l.id) }, () => { if (!done().includes(l.id)) keep.set('lessons', [...done(), l.id]); steps(); road(); shelfNow(); window.shareLessons?.(); }); words.append(quiz);
  const said = [h, ...words.querySelectorAll(':scope > p')].map(x => [x, x.textContent]); said.splice(1, 0, [stage, t(SEEN[l.id])]); const a0 = l.flip ? [l.no, l.yes] : [l.yes, l.no]; said.push([quiz, `${t(l.q)} ${t(a0[0])}. ${t({ e: 'Or', h: 'Ya' })}: ${t(a0[1])}.`]); if (l.more) { const m = el('p', 'more'); m.append(el('b', '', t({ e: 'Also know: ', h: 'Yeh bhi jaaniye: ' })), t(l.more)); quiz.before(m); said.push([m, m.textContent]); } h.after(listen(l, said));
  if (l.src) { const p = el('p', 'src', t(CHECKED) + ' '); l.src.forEach(([n, u], i) => { const a = el('a', '', n); a.href = u; a.target = '_blank'; a.rel = 'noopener'; p.append(i ? ', ' : '', a); }); words.append(p); }
  const next = LESSONS.find((x, i) => i > at && !done().includes(x.id)) || LESSONS.find((x, i) => i < at && !done().includes(x.id)) || (done().includes(LESSONS[at].id) ? LESSONS[at + 1] : null), a = el('a', 'go', next ? t({ e: 'Next lesson', h: 'Agla lesson' }) : t({ e: 'Practise it', h: 'Practice kijiye' })); a.href = next ? '#' + next.id : '/app'; const p = el('p', 'next'); p.append(a); words.append(p);
}
drawn.push(lesson); addEventListener('hashchange', () => { lesson(); scrollTo(0, 0); $('#title').focus({ preventScroll: true }); }); window.onLessons = lesson; speakLang();
