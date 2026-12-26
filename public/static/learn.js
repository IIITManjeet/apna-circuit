function lesson() {
  const at = Math.max(0, LESSONS.findIndex(l => l.id === location.hash.slice(1))), l = LESSONS[at], box = $('#lesson'), stage = el('div', 'stage'), words = el('div', 'words');
  const steps = () => $('#steps').replaceChildren(...LESSONS.map((x, i) => { const a = el('a', done().includes(x.id) ? 'got' : ''); a.href = '#' + x.id; a.setAttribute('aria-label', t(x.t)); a.title = t(x.t); if (i === at) a.setAttribute('aria-current', 'step'); return a; })); steps();
  Object.assign(state, { s: 25180, put: false, days: 7, news: false, drop: 10, all: false }); const h = el('h1', '', t(l.t)); h.id = 'title'; h.tabIndex = -1; h.style.outline = 'none'; const cover = $('#cover'), pic = picture(l.id); pic.loading = 'eager'; cover.className = 'cover t' + at % 4; cover.replaceChildren(h, pic); box.replaceChildren(stage, words); figure(l.id, stage, false); words.append(...l.p.map(x => el('p', '', t(x))));
  const quiz = el('div', 'quiz'); quiz.append(el('h3', '', t(l.q))); question(quiz, l, () => { if (!done().includes(l.id)) keep.set('lessons', [...done(), l.id]); steps(); }); words.append(quiz);
  if (l.src) { const p = el('p', 'src', t(CHECKED) + ' '); l.src.forEach(([n, u], i) => { const a = el('a', '', n); a.href = u; a.target = '_blank'; a.rel = 'noopener'; p.append(i ? ', ' : '', a); }); words.append(p); }
  const next = LESSONS[at + 1], a = el('a', 'go', next ? t({ e: 'Next lesson', h: 'Agla lesson' }) : t({ e: 'Practise it', h: 'Practice kijiye' })); a.href = next ? '#' + next.id : '/app'; const p = el('p', 'next'); p.append(a); words.append(p);
}
drawn.push(lesson); addEventListener('hashchange', () => { lesson(); scrollTo(0, 0); $('#title').focus({ preventScroll: true }); }); speakLang();
