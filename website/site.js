/* Adds to pages that already work without it: search, the front page carcass, the compare
   filters, previews of links, and steps that can be ticked off. */
{
const $ = id => document.getElementById(id);
const BASE = new URL('..', document.currentScript.src);               // the root of the site
const asset = name => fetch(new URL('assets/' + name, BASE)).then(r => { if (!r.ok) throw Error(name); return r.json(); });
const to = u => new URL(u, BASE).href;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const cap = s => s[0].toUpperCase() + s.slice(1);
const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ø/g, 'o').replace(/æ/g, 'ae').toLowerCase();
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const rate = r => r ? `<div class="rate">${Object.entries(r).map(([k, v]) => `<span>${cap(k)}</span><i class="r${v}" aria-hidden="true"></i><span>${v}</span>`).join('')}</div>` : '';

let loading;                                                          // every card in brief, fetched once, when first needed
const index = () => loading ??= asset('index.json').then(rows => {
  const by = new Map();
  for (const c of rows) {
    c.ft = fold(c.t); c.fn = Object.entries(c.n || {}).map(([k, v]) => [k, v, fold(v)]);
    c.fa = fold([c.t, c.d || '', c.in, ...Object.values(c.n || {})].join(' ')); by.set(c.u, c);
  }
  return {rows, by};
}).catch(e => { loading = null; throw e; });

/* ---------- the carcass on the front page: a first press shows the cut, the button opens it ---------- */
if ($('beast')) {
  const beast = $('beast'), pick = $('pick'), animals = $('animals'); let drawings;
  const show = async u => {
    const c = (await index()).by.get(u);
    beast.querySelectorAll('.c').forEach(x => x.classList.toggle('on', x.dataset.u === u));
    pick.innerHTML = `<h2>${esc(c.t)}</h2><p class="also">${Object.entries(c.n || {}).slice(0, 4).map(([k, v]) => `<b>${esc(k)}</b> ${esc(v)}`).join(', ')}</p>${rate(c.r)}<p>${esc(c.d || '')}</p><a class="btn" href="${to(u)}">How to cook it</a>`;
  };
  const plainClick = e => !(e.ctrlKey || e.metaKey || e.shiftKey || e.button);
  beast.addEventListener('click', e => { const c = e.target.closest('.c'); if (!c || !plainClick(e)) return;
    e.preventDefault(); show(c.dataset.u).catch(() => { location.href = to(c.dataset.u); }); });
  animals.addEventListener('click', async e => { const a = e.target.closest('a'); if (!a || !plainClick(e)) return;
    e.preventDefault();
    try {
      drawings ??= await asset('carcasses.json'); const d = drawings.find(x => x.key === a.dataset.a);
      beast.innerHTML = d.svg.replace(/"ref:([^"]*)"/g, (m, u) => `"${to(u)}"`);
      animals.querySelectorAll('a').forEach(x => x === a ? x.setAttribute('aria-current', 'true') : x.removeAttribute('aria-current'));
      await show(d.first);
    } catch { location.href = a.href; } });
  const strip = $('strip'), step = d => strip.scrollBy({left: d * strip.clientWidth * .8, behavior: calm ? 'auto' : 'smooth'});
  document.querySelector('.arrows').hidden = false;
  $('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
  strip.onkeydown = e => { if (e.target === strip && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); step(e.key === 'ArrowLeft' ? -1 : 1); } };
}

/* ---------- compare: the filters live in the address, so a view can be sent to someone ---------- */
if ($('grid')) {
  const form = $('filters'), body = $('grid').tBodies[0], heads = [...$('grid').tHead.rows[0].cells], rows = [...body.rows];
  const BANDS = {low: [1, 2], mid: [3, 3], high: [4, 5]}, axes = heads.map(h => h.dataset.a), q = new URLSearchParams(location.search);
  const usual = $('grid').dataset.sort;
  let sort = axes.includes(q.get('sort')) ? q.get('sort') : axes.find(a => q.get(a) && a !== 'name') || usual, dir = q.get('dir') === 'up' ? 1 : -1;
  if (sort === 'name' && !q.get('dir')) dir = 1;
  form.hidden = false;
  for (const s of form.elements) { s.value = q.get(s.name) || ''; if (s.selectedIndex < 0) s.value = ''; }
  const val = (r, a) => +r.cells[axes.indexOf(a)].textContent, name = r => r.cells[0].firstChild.textContent;
  const draw = first => {
    const want = [...form.elements].filter(s => s.value); let n = 0;
    for (const r of rows) { const ok = want.every(s => s.name === 'kind' ? r.dataset.kind === s.value : val(r, s.name) >= BANDS[s.value][0] && val(r, s.name) <= BANDS[s.value][1]); r.hidden = !ok; n += ok; }
    rows.sort((a, b) => sort === 'name' ? name(a).localeCompare(name(b)) * dir : (val(a, sort) - val(b, sort)) * dir || name(a).localeCompare(name(b)));
    body.append(...rows);
    heads.forEach(h => h.dataset.a === sort ? h.setAttribute('aria-sort', dir < 0 ? 'descending' : 'ascending') : h.removeAttribute('aria-sort'));
    $('n').textContent = n === rows.length ? `All ${n}` : `${n} of ${rows.length}`; $('none').hidden = n > 0; $('clear').hidden = !want.length;
    if (first) return;
    const p = new URLSearchParams(want.map(s => [s.name, s.value])); if (sort !== usual || dir > 0) { p.set('sort', sort); p.set('dir', dir > 0 ? 'up' : 'down'); }
    history.replaceState(null, '', p.size === 0 || !String(p) ? location.pathname : '?' + p);
  };
  heads.forEach(h => { const b = document.createElement('button'); b.type = 'button'; b.textContent = h.textContent; h.textContent = ''; h.append(b);
    b.onclick = () => { const a = h.dataset.a; if (sort === a) dir *= -1; else { sort = a; dir = a === 'name' ? 1 : -1; } draw(); }; });
  form.onchange = () => draw(); form.onsubmit = e => e.preventDefault();
  $('clear').onclick = () => { for (const s of form.elements) s.value = ''; draw(); };
  draw(true);
}

/* ---------- a dish's steps can be ticked off ---------- */
document.querySelectorAll('.dish > ol').forEach(ol => { ol.classList.add('steps');
  [...ol.children].forEach((li, i) => { const text = document.createElement('div'), b = document.createElement('button'); text.append(...li.childNodes);
    b.className = 'tick'; b.textContent = i + 1; b.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-label', `Step ${i + 1} done`);
    b.onclick = () => b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true'); li.append(b, text); }); });

/* ---------- a look at a linked card without leaving the page ---------- */
if (matchMedia('(hover:hover)').matches && document.querySelector('.cardhead')) {
  const peek = document.createElement('div'); peek.id = 'peek'; peek.hidden = true; document.body.append(peek); let over;
  document.querySelector('main').addEventListener('mouseover', async e => {
    const a = e.target.closest('.text a, .many a, .built a'); over = a; if (!a || a.getAttribute('href').startsWith('#')) { peek.hidden = true; return; }
    let c; try { c = (await index()).by.get(a.href.split('#')[0].slice(BASE.href.length)); } catch { return; }
    if (!c || over !== a) return;
    peek.innerHTML = `<strong>${esc(c.t)}</strong>${esc(c.d || '')}${rate(c.r)}`; peek.hidden = false;
    const r = a.getBoundingClientRect(), h = peek.offsetHeight, up = r.bottom + h + 20 > innerHeight;
    peek.style.left = Math.max(12, Math.min(r.left, innerWidth - 350)) + 'px'; peek.style.top = scrollY + (up ? r.top - h - 8 : r.bottom + 8) + 'px'; });
  document.querySelector('main').addEventListener('mouseleave', () => { over = null; peek.hidden = true; });
}

/* ---------- search: titles, names in any language, then the full text ---------- */
{
  const open = $('open-search'), dlg = document.createElement('dialog'); dlg.id = 'search'; dlg.setAttribute('aria-label', 'Search');
  dlg.innerHTML = '<div class="sbar"><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="högrev, paleron, collagen…" aria-label="Search the book"><button id="close-search">Close</button></div><div id="hits"></div>';
  document.body.append(dlg); open.hidden = false;
  const q = $('q'), hits = $('hits'); let book = null, texts = null, sel = 0;
  const show = async () => {
    if (dlg.open) return; dlg.showModal(); q.select(); find();
    try {
      if (!book) { book = await index(); find(); }
      if (!texts) { texts = (await asset('text.json')).map(({u, x}) => ({c: book.by.get(u), x, f: fold(x)})); if (dlg.open) find(); }
    } catch { hits.innerHTML = '<p>The search could not be loaded. Check the connection and try again.</p>'; }
  };
  const find = () => {
    const w = fold(q.value.trim()); sel = 0;
    if (!w) { hits.innerHTML = '<p>Search by English name, by the name in another language, or for any words in the text.</p>'; return; }
    if (!book) { hits.innerHTML = '<p>Opening the index…</p>'; return; }
    const words = w.split(/\s+/), found = [];
    for (const c of book.rows) {
      const t = c.ft, via = c.fn.find(([, , f]) => f === w) || c.fn.find(([, , f]) => f.split(/[^a-z0-9\u0100-\uffff]+/).some(x => x.startsWith(w)));
      let n = t === w ? 100 : t.startsWith(w) ? 80 : t.split(/[^a-z0-9]+/).some(x => x.startsWith(w)) ? 66 : 0;
      if (via) n = Math.max(n, via[2] === w ? 90 : 60);
      if (!n && words.every(x => c.fa.includes(x))) n = 30;
      if (n) found.push({c, via, n: n - (c.intro ? 3 : 0) + Math.min(c.w || 0, 40) / 20});
    }
    found.sort((a, b) => b.n - a.n || a.c.t.localeCompare(b.c.t));
    const seen = new Set(found.map(o => o.c)), deep = [];
    if (w.length > 2 && texts) for (const {c, x, f} of texts) {
      if (seen.has(c)) continue; const at = f.indexOf(w); if (at < 0 && !words.every(y => f.includes(y))) continue;
      const p = f.length !== x.length ? -1 : at < 0 ? f.indexOf(words[0]) : at, len = at < 0 ? words[0].length : w.length;
      deep.push({c, n: at < 0 ? 0 : f.split(w).length, line: p < 0 ? esc(c.d || '') : `…${esc(x.slice(Math.max(0, p - 50), p))}<mark>${esc(x.slice(p, p + len))}</mark>${esc(x.slice(p + len, p + len + 80))}…`});
    }
    deep.sort((a, b) => b.n - a.n);
    const row = (c, line) => `<a href="${to(c.u)}"><strong>${esc(c.t)}</strong><small>${esc(c.in)}</small><span>${line}</span></a>`;
    hits.innerHTML = found.slice(0, 24).map(({c, via}) => row(c, via && !c.ft.startsWith(w) ? `${esc(via[0])}: ${esc(via[1])}` : esc(c.d || ''))).join('')
      + (deep.length ? `<p>In the text of ${deep.length} other ${deep.length > 1 ? 'cards' : 'card'}</p>` + deep.slice(0, 24).map(d => row(d.c, d.line)).join('') : '')
      || `<p>${texts ? 'Nothing in the book matches that.' : 'Looking through the text…'}</p>`;
    mark();
  };
  const mark = () => hits.querySelectorAll('a').forEach((a, i) => { a.classList.toggle('sel', i === sel); if (i === sel && sel) a.scrollIntoView({block: 'nearest'}); });
  q.oninput = find; open.onclick = show; $('close-search').onclick = () => dlg.close();
  dlg.onkeydown = e => { const as = hits.querySelectorAll('a');
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(as.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); mark(); }
    else if (e.key === 'Enter' && e.target === q) { e.preventDefault(); as[sel]?.click(); } };
  dlg.onclick = e => { if (e.target === dlg || e.target.closest('#hits a')) dlg.close(); };
  addEventListener('keydown', e => { if ((e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) || (e.key === 'k' && (e.ctrlKey || e.metaKey))) { e.preventDefault(); show(); } });
}
}
