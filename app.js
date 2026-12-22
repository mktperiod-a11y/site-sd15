{
  document.documentElement.classList.add('js');
  // 휴대폰: 고른 열 하나만 보여 준다
  for (const box of document.querySelectorAll('.chips')) {
    const tables = document.querySelectorAll(box.dataset.for);
    const pick = c => {
      for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.c === c);
      for (const t of tables) for (const e of t.querySelectorAll('[data-c]')) e.classList.toggle('on', e.dataset.c === c);
    };
    box.addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick(b.dataset.c); });
    pick(box.dataset.start);
  }
  // 열 제목: 누르면 금액 낮은 순, 다시 누르면 원래 순서. 값이 없는 줄은 뒤로.
  for (const t of document.querySelectorAll('table.sort')) {
    const body = t.tBodies[0], first = [...body.rows];
    t.tHead.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      const th = b.parentElement, on = th.getAttribute('aria-sort') !== 'ascending';
      for (const h of t.tHead.rows[0].cells) h.removeAttribute('aria-sort');
      if (on) th.setAttribute('aria-sort', 'ascending');
      const v = r => +(r.cells[th.cellIndex].dataset.v || Infinity);
      body.append(...(on ? [...first].sort((a, z) => v(a) === v(z) ? 0 : v(a) - v(z)) : first));
    });
  }
}
