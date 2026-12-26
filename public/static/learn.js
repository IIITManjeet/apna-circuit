function lesson() {
  const at = Math.max(0, LESSONS.findIndex(l => l.id === location.hash.slice(1))), l = LESSONS[at], box = $("#lesson");
  shelf($('#index'), l.id);
  const h = el('h2', '', t(l.t)); h.id = 'title'; h.tabIndex = -1; box.replaceChildren(h, ...l.p.map(x => el('p', '', t(x))));
  if (l.rows) { const table = el('table'); table.append(...l.rows.map(([a, b]) => { const r = el('tr'), th = el('th', '', t(a)); th.scope = 'row'; r.append(th, el('td', '', t(b))); return r; })); box.append(table); }
  const quiz = el('div', 'quiz'); quiz.append(el('h3', '', t(l.q)));
  const stamp = () => { if (!quiz.querySelector('.stamp')) quiz.append(el('span', 'stamp', t({ e: 'Understood', h: 'Samajh liya' }))); };
  question(quiz, l, () => { stamp(); if (!done().includes(l.id)) keep.set('lessons', [...done(), l.id]); shelf($('#index'), l.id); });
  if (done().includes(l.id)) stamp(); box.append(quiz);
  if (l.src) { const p = el('p', 'src', t(CHECKED) + ' '); l.src.forEach(([n, u], i) => { const a = el('a', '', n); a.href = u; a.target = '_blank'; a.rel = 'noopener'; p.append(i ? ', ' : '', a); }); box.append(p); }
  const next = LESSONS[at + 1], a = el('a', 'go', next ? t({ e: 'Next: ', h: 'Agla: ' }) + t(next.t) : t({ e: 'Practise with pretend money', h: 'Pretend paise se practice kijiye' })); a.href = next ? '#' + next.id : '/app'; const p = el('p', 'next'); p.append(a); box.append(p);
}
drawn.push(lesson); addEventListener('hashchange', () => { lesson(); scrollTo(0, 0); if (innerWidth <= 900) $('#title').scrollIntoView(); $('#title').focus({ preventScroll: true }); });
speakLang(); if (location.hash && innerWidth <= 900) $('#title').scrollIntoView();
