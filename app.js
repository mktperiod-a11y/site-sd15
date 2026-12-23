{
  document.documentElement.classList.add('js');
  const press = (box, on) => { for (const b of box.children) b.setAttribute('aria-pressed', b === on); };
  // 좁은 화면: 고른 열만 보이고, 그 상품이 없는 업체는 숨긴다(style.css의 .on/.off)
  for (const box of document.querySelectorAll('.chips')) {
    const pick = b => {
      const c = b.dataset.c;
      press(box, b);
      for (const t of document.querySelectorAll(box.dataset.for)) {
        for (const e of t.querySelectorAll('[data-c]')) e.classList.toggle('on', e.dataset.c === c);
        let n = 0;
        for (const r of t.tBodies[0].rows) {
          const off = !r.querySelector(`[data-c="${c}"][data-v]`);
          r.classList.toggle('off', off); n += off;
        }
        // 정렬해 둔 채 금액을 바꾸면 새 금액 기준으로 다시 정렬한다
        if (t.querySelector('[aria-sort]') && !t.querySelector(`th[data-c="${c}"][aria-sort]`)) t.querySelector(`th[data-c="${c}"] button`).click();
        t.parentElement.nextElementSibling.textContent = n ? `${n}곳은 확인된 ${b.textContent} 상품 없음` : '';
      }
    };
    box.addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick(b); });
    pick(box.querySelector(`[data-c="${box.dataset.start}"]`));
  }
  // 정액제 종류 탭
  const tabs = document.querySelector('.tabs'), panes = [...document.querySelectorAll('.g')];
  const show = i => {
    press(tabs, tabs.children[i]);
    panes.forEach((p, k) => p.classList.toggle('on', k === i));
  };
  tabs.addEventListener('click', e => { const i = [...tabs.children].indexOf(e.target.closest('button')); if (i >= 0) show(i); });
  show(0);
  // 열 제목: 누르면 정액제는 낮은 순, 금액권(data-desc)은 보너스 많은 순, 다시 누르면 원래 순서. 값이 없는 줄은 뒤로.
  for (const t of document.querySelectorAll('table.sort')) {
    const dir = 'desc' in t.dataset ? -1 : 1, order = dir < 0 ? 'descending' : 'ascending';
    const body = t.tBodies[0], first = [...body.rows];
    t.tHead.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      const th = b.parentElement, on = th.getAttribute('aria-sort') !== order;
      for (const h of t.tHead.rows[0].cells) h.removeAttribute('aria-sort');
      if (on) th.setAttribute('aria-sort', order);
      t.querySelector('.by').textContent = on ? (dir < 0 ? '보너스 많은 순' : '낮은 가격순') : '';
      const v = r => +(r.cells[th.cellIndex].dataset.v || dir * Infinity);
      body.append(...(on ? [...first].sort((a, z) => v(a) === v(z) ? 0 : dir * (v(a) - v(z))) : first));
    });
  }
  // 업체 상세: 주소의 #업체로 연다. 휴대폰 뒤로 가기로도 닫힌다
  const dlg = document.querySelector('dialog'), slot = dlg.querySelector('div');
  const all = new Map([...document.querySelectorAll('#detail article')].map(a => ['#' + a.id, a]));
  for (const a of all.values()) a.removeAttribute('id');
  let pushed = false;
  const sync = () => {
    const a = all.get(location.hash);
    if (!a) { if (dlg.open) dlg.close(); return; }
    slot.replaceChildren(a);
    if (!dlg.open) dlg.showModal();
    dlg.scrollTop = 0;
    const name = dlg.querySelector('.bar strong');
    name.textContent = a.querySelector('h3').textContent;
    name.focus({preventScroll: true});
  };
  for (const t of document.querySelectorAll('.pick')) t.tBodies[0].addEventListener('click', e => {
    const a = e.target.closest('.v');
    if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    pushed = true;
    history.pushState(null, '', a.hash);
    sync();
  });
  dlg.addEventListener('click', e => { if (e.target === dlg || e.target.closest('.close')) dlg.close(); });
  dlg.addEventListener('close', () => {
    if (!all.has(location.hash)) return;
    if (pushed) history.back(); else history.replaceState(null, '', location.pathname + location.search);
    pushed = false;
  });
  addEventListener('popstate', sync);
  sync();
}
