(() => {
  const $ = s => document.querySelector(s), KEY = 'dandan206', AS = window.ASSET, still = matchMedia('(prefers-reduced-motion: reduce)');
  const el = (t, a = {}, ...c) => { const e = document.createElement(t); for (const k in a) { if (k === 'on') for (const n in a.on) e.addEventListener(n, a.on[n]); else if (k in e && k !== 'list' && !k.includes('-')) e[k] = a[k]; else e.setAttribute(k, a[k]); } e.append(...c.flat().filter(x => x != null)); return e; };
  const SKIN = {
    A: { w: 640, h: 820, pad: '', lcd: [46, 60, 414, 152, 20], win: [150, 186, 598, 634, 16], sw: [150, 650, 598, 700, 25], orb: [528, 102, 54], tr: i => [192 + 73 * i, 751, 24], cat: i => [38, 186 + 51.2 * i, 98] },
    B: { w: 390, h: 372, lcd: [20, 26, 284, 76, 13], win: [16, 96, 374, 304, 11], sw: [16, 258, 374, 304, 11], orb: [336, 50, 29], tr: i => [47 + 59.2 * i, 335, 20] },
  };
  const START = { top: { id: 't_baby', v: 'pink' }, bottom: { id: 'b_bubble', v: 'pink' }, shoes: { id: 's_sneak', v: 'putih' }, hair: { id: 'h_bob', v: 'cokelat' } };
  const FACE0 = { skin: 'sawo', iris: 'cokelat', lid: MAKEUP.lid.o[0]?.[0], lip: MAKEUP.lip.o[0]?.[0], brow: 'hitam' };
  const S = { wear: structuredClone(START), makeup: { ...FACE0 }, expr: 'open', brief: null, cat: 'top', sel: null, locks: [], saves: [], hist: [], best: {}, combos: [], wall: 'rumput', vol: 70, muted: false, fit: false, stash: null };
  let undo = [], redo = [], small = false, live, started = false, chatTimer = [], tipT;

  /* ---------- simpanan ---------- */
  const okWear = w => { const o = {}; for (const s in w || {}) { const x = w[s], i = x && ITEM[x.id]; if (i && i.slot === s && i.v.some(v => v.k === x.v) && AS.items[i.slot === 'hair' ? i.id + '_f' : i.id]) o[s] = { id: x.id, v: x.v }; } return o; };
  const okFace = m => { const o = { ...S.makeup }; for (const k in MAKEUP) if (m && MAKEUP[k].o.some(x => x[0] === m[k])) o[k] = m[k]; return o; };
  function load() {
    try {
      const d = JSON.parse(localStorage.getItem(KEY)); if (!d || d.ver !== 1) return;
      const w = okWear(d.wear); if (w.hair) { S.wear = w; S.stash = d.stash ? okWear(d.stash) : null; } S.makeup = okFace(d.makeup);
      for (const k of ['expr', 'cat', 'wall', 'vol', 'muted', 'best', 'hist', 'combos', 'locks', 'brief']) if (d[k] !== undefined) S[k] = d[k];
      const arr = a => Array.isArray(a) ? a.filter(x => typeof x === 'string') : []; S.locks = arr(S.locks); S.hist = arr(S.hist); S.combos = arr(S.combos); if (!S.best || typeof S.best !== 'object') S.best = {}; S.vol = S.vol >= 0 && S.vol <= 100 ? +S.vol : 70;
      if (!EXPR[S.expr]) S.expr = 'open'; if (!CATS.some(c => c.id === S.cat)) S.cat = 'top'; if (!WALLS.some(x => x[0] === S.wall)) S.wall = 'rumput'; if (!BRIEFS.some(b => b.id === S.brief)) S.brief = null;
      S.saves = (Array.isArray(d.saves) ? d.saves : []).filter(x => x && x.wear && okWear(x.wear).hair).map(x => ({ ...x, wear: okWear(x.wear), makeup: okFace(x.makeup), expr: EXPR[x.expr] ? x.expr : 'open' })).slice(0, 24);
    } catch { }
  }
  function save() { try { const { sel, fit, ...d } = S; localStorage.setItem(KEY, JSON.stringify({ ver: 1, ...d })); return true; } catch { return false; } }
  const snap = () => JSON.stringify({ wear: S.wear, makeup: S.makeup, expr: S.expr, stash: S.stash });
  function push(before) { if (before === snap()) return; undo.push(before); if (undo.length > 50) undo.shift(); redo = []; }
  function back(a, b, name) { if (busy || !a.length) return; b.push(snap()); Object.assign(S, JSON.parse(a.pop())); SFX.play('item_remove'); lcd(name); render(-1); }

  const brief = () => BRIEFS.find(b => b.id === S.brief);
  const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('show'); clearTimeout(tipT); tipT = setTimeout(() => e.classList.remove('show'), 3600); };
  const cur = () => CATS.find(c => c.id === S.cat);
  const pic = (c, id, v) => { const T = AS.thumbs[c], n = T.p[`${id}_${v}`]; return el('i', { className: 'pic', style: `background-image:url(img/t/${c}.webp);background-size:${T.c * 100}% ${T.r * 100}%;background-position:${T.c > 1 ? n % T.c / (T.c - 1) * 100 : 0}% ${T.r > 1 ? Math.floor(n / T.c) / (T.r - 1) * 100 : 0}%` }); };
  const inCat = () => ITEMS.filter(i => cur().slots.includes(i.slot) && AS.thumb[i.id]);

  /* ---------- memakai dan melepas ---------- */
  function dressRules(slot, i) {
    const w = S.wear, m = [];
    if (slot === 'dress') {
      const leg = w.bottom && ITEM[w.bottom.id].leg, keep = leg === 'wide' || leg === 'slim';
      if (!w.dress) S.stash = { top: w.top, bottom: keep ? null : w.bottom }; delete w.top; if (w.bottom && !keep) delete w.bottom;
    }
    if (slot === 'top' && w.dress) { delete w.dress; if (!w.bottom && S.stash?.bottom) w.bottom = S.stash.bottom; const o = w.belt && w.bottom && ITEM[w.bottom.id].belted; if (o) delete w.belt; m.push('Dress dilepas, ganti atasan.' + (o ? ` ${ITEM[w.bottom.id].n} sudah ada sabuknya.` : '')); }
    if (slot === 'bottom' && w.dress && !['wide', 'slim'].includes(i.leg)) { delete w.dress; if (S.stash?.top) w.top = S.stash.top; m.push('Dress dilepas. Di bawah dress cuma muat celana panjang.'); }
    const shoe = i.slot === 'shoes' ? i : w.shoes && ITEM[w.shoes.id], sock = i.slot === 'socks' ? i : w.socks && ITEM[w.socks.id];
    if (slot === 'shoes' && shoe.boot && sock && sock.over) { delete w.socks; m.push(`${sock.n} dilepas, nggak muat di luar bot.`); }
    if (slot === 'socks' && sock.over && shoe && shoe.boot) { delete w.shoes; m.push(`${shoe.n} dilepas. ${sock.n} butuh sepatu pendek.`); }
    if (i.belted && w.belt) { delete w.belt; m.push(`${i.n} sudah ada sabuknya.`); }
    if (i.hand) { const o = slot === 'bag' ? 'held' : 'bag', x = w[o] && ITEM[w[o].id]; if (x && x.hand) { delete w[o]; m.push(`Tangan satunya lagi tolak pinggang. ${x.n} ditaruh dulu.`); } }
    return m;
  }
  function wear(id, v, quiet) {
    if (busy) return; tuck();
    const i = ITEM[id], w = S.wear, was = w[i.slot], b = snap(); S.sel = id;
    if (was && was.id === id && (!v || was.v === v)) {
      if (i.slot === 'hair') { SFX.play('tick'); lcd(i.n); return grid(); }
      delete w[i.slot]; if (i.slot === 'dress' && S.stash) { if (!w.top && S.stash.top) w.top = S.stash.top; if (!w.bottom && S.stash.bottom) w.bottom = S.stash.bottom; S.stash = null; if (w.belt && w.bottom && ITEM[w.bottom.id].belted) { delete w.belt; toast(`${ITEM[w.bottom.id].n} sudah ada sabuknya.`); } }
      push(b); SFX.play('item_remove'); lcd('Lepas ' + i.n); return render(-1);
    }
    const own = i.slot === 'belt' && !was && ['dress', 'bottom'].map(s => w[s] && ITEM[w[s].id]).find(x => x && x.belted);
    if (own) { SFX.play('tick'); lcd(i.n); toast(`${own.n} sudah ada sabuknya.`); return; }
    const msg = was ? [] : dressRules(i.slot, i); if (was && i.hand) msg.push(...dressRules(i.slot, i)); if (was && ['bottom', 'shoes', 'socks', 'dress', 'belt'].includes(i.slot)) msg.push(...dressRules(i.slot, i));
    w[i.slot] = { id, v: v || (was && was.id === id ? was.v : last[id]) || i.v[0].k }; last[id] = w[i.slot].v;
    push(b); if (!quiet) SFX.wear(i); lcd(i.n); if (msg.length) toast(msg[0]); render(1);
  }
  const last = {};
  function face(k, v) { if (busy) return; const b = snap(); if (k === 'expr') S.expr = v; else S.makeup[k] = v; push(b); SFX.play('tick'); lcd(k === 'expr' ? EXPR[v] : MAKEUP[k].o.find(o => o[0] === v)[1]); render(1); }

  function shuffle() {
    if (busy) return; tuck();
    const b = snap(), rnd = a => a[Math.floor(Math.random() * a.length)], w = {}, L = new Set(S.locks), fam = new Set(), have = s => ITEMS.filter(i => i.slot === s && AS.thumb[i.id]);
    for (const s of S.locks) if (S.wear[s]) { w[s] = S.wear[s]; const f = ITEM[w[s].id].v.find(v => v.k === w[s].v)?.f; if (!NEUTRAL.has(f)) fam.add(f); }
    const put = s => { if (L.has(s)) return; const p = have(s).filter(i => !(s === 'shoes' && i.boot && w.socks && ITEM[w.socks.id].over) && !(i.belted && w.belt)); if (!p.length) return; for (let n = 0; n < 24; n++) { const i = rnd(p), v = rnd(i.v); if (NEUTRAL.has(v.f) || fam.has(v.f) || fam.size < 3 || s === 'hair') { if (!NEUTRAL.has(v.f) && s !== 'hair') fam.add(v.f); w[s] = { id: i.id, v: v.k }; return; } } };
    const useDress = L.has('dress') && w.dress ? true : (w.top || w.bottom) ? false : Math.random() < .28;
    if (useDress) put('dress'); else { put('top'); put('bottom'); }
    put('shoes'); put('hair'); for (const [s, p] of [['outer', .4], ['socks', .45], ['neck', .45], ['belt', .3], ['face', .35], ['hat', .4]]) if (Math.random() < p) put(s);
    if (Math.random() < .7) put(Math.random() < .55 ? 'bag' : 'held'); if (w.bag && w.held && ITEM[w.bag.id].hand) delete w[L.has('held') ? 'bag' : 'held'];
    if (w.socks && w.shoes && ITEM[w.socks.id].over && ITEM[w.shoes.id].boot) delete w[L.has('socks') ? 'shoes' : 'socks'];
    if (w.belt && [w.dress, w.bottom].some(x => x && ITEM[x.id].belted)) delete w.belt;
    if (!w.hair) w.hair = S.wear.hair; S.wear = w; S.stash = null; push(b); SFX.play('hangers', { g: .6 }); lcd('Acak lemari'); render(1);
  }

  /* ---------- tampilan bodi alat ---------- */
  const ICON = {
    undo: '<path d="M9 5 4 10l5 5M4.500 10H14a5 5 0 0 1 0 10h-3"/>', redo: '<path d="m15 5 5 5-5 5M19.500 10H10a5 5 0 0 0 0 10h3"/>',
    shuffle: '<path d="M3 7h3.500c5 0 5.500 10 10.500 10h4M3 17h3.500c2 0 3.200-1.600 4.200-3.500M13.500 9.500C14.400 8 15.500 7 17 7h4M18 4l3 3-3 3M18 14l3 3-3 3"/>',
    lock: '<path d="M7.500 11V8a4.500 4.500 0 0 1 9 0v3"/><rect x="5" y="11" width="14" height="9.500" rx="1.500" fill="#fff"/>',
    cam: '<path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.600"/>', heart: '<path d="M5 3.500h11l3.500 3.500v13.500h-14.500zM8 3.500v5h7v-5M8 20.500v-7h8.500v7"/>',
  };
  const svg = n => `<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.300" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[n]}</svg>`;
  const TR = [['undo', 'Urungkan', 'Balik'], ['redo', 'Ulangi', 'Maju'], ['shuffle', 'Acak baju', 'Acak'], ['lock', 'Kunci kategori ini saat acak', 'Kunci'], ['heart', 'Simpan dandanan', 'Simpan'], ['cam', 'Foto stiker', 'Foto']];
  function buildShell() {
    const c = $('#cats'), t = $('#tr'); c.textContent = t.textContent = '';
    CATS.forEach((x, i) => c.append(el('button', { className: 'key', role: 'tab', id: 'cat-' + x.id, on: { click: () => go(x.id) } }, el('span', { textContent: x.n }))));
    TR.forEach(([k, n, s], i) => { const b = el('button', { className: 'key', id: 'tr-' + k, title: n, 'aria-label': n, on: { click: () => act[k]() } }); b.innerHTML = svg(k) + `<small aria-hidden="true">${s}</small>`; t.append(b); });
  }
  const act = {
    undo: () => back(undo, redo, 'Balik'), redo: () => back(redo, undo, 'Maju'), shuffle,
    lock() { const s = lockSlots(); if (!s.length) { SFX.play('error'); return toast(S.cat === 'makeup' ? 'Muka nggak ikut diacak, jadi nggak usah dikunci.' : 'Pakai dulu bajunya, baru bisa dikunci.'); } const on = s.every(x => S.locks.includes(x)); S.locks = on ? S.locks.filter(x => !s.includes(x)) : [...new Set([...S.locks, ...s])]; SFX.play('clasp'); lcd((on ? 'Buka kunci ' : 'Kunci ') + cur().n); render(0); },
    heart: saveLook, cam: () => openBooth(),
  };
  const lockSlots = () => cur().slots.filter(s => S.wear[s]);
  const px = (e, b, r) => { e.style.left = b[0] + 'px'; e.style.top = b[1] + 'px'; e.style.width = b[2] - b[0] + 'px'; e.style.height = b[3] - b[1] + 'px'; if (r != null) e.style.borderRadius = r + 'px'; };
  function layout() {
    const W = innerWidth, H = innerHeight, sm = W < 900 || W / H < 1.05, nar = W < 1180; if (sm !== small || nar !== layout.nar || !layout.done) { small = sm; layout.nar = nar; document.body.classList.toggle('small', sm); layout.done = 1; chat(sm || W < 1180 ? false : true, true); }
    const K = small ? SKIN.B : SKIN.A, sh = $('#shell'), round = (e, [x, y, r]) => { px(e, [x - r, y - r, x + r, y + r]); e.style.setProperty('--p', `${-(x - r) - 24}px ${-(y - r) - 24}px`); };
    px($('#lcd'), K.lcd, K.lcd[4]); px($('#win'), K.win, K.win[4]); px($('#sw'), K.sw, K.sw[4]); round($('#orb'), K.orb); [...$('#tr').children].forEach((b, i) => round(b, K.tr(i)));
    [...$('#cats').children].forEach((b, i) => { if (small) return; const [x, y, w] = K.cat(i); b.style.left = x + 'px'; b.style.top = y + 'px'; b.style.width = w + 'px'; b.style.setProperty('--p', `${-x - 24}px ${-y - 24}px`); });
    let k, area;
    if (small && W / H > 1.25) { k = Math.min((H - 52) / K.h, W * .56 / K.w); const x = W - K.w * k - 8; sh.style.left = x + 'px'; sh.style.top = H - K.h * k - 2 + 'px'; area = [0, 48, x, H]; }
    else if (small) { k = Math.min(W / K.w, H * .5 / K.h, 1.45); sh.style.left = (W - K.w * k) / 2 + 'px'; sh.style.top = H - K.h * k - 2 + 'px'; area = [0, 48, W, H - K.h * k + 4]; }
    else { k = Math.min((H - 40 - 14) / K.h, W * .5 / K.w, 1.25); const x = W - K.w * k - Math.max(10, (W - 1440) * .06); sh.style.left = x + 'px'; sh.style.top = (H - 40 - K.h * k) / 2 + 'px'; const l = W < 1180 ? 90 : 390; area = [l, 6, x + 8, H - 40]; }
    sh.style.setProperty('--k', k);
    /* boneka: kaki di atas dudukan. Kotak kanvas 1250x2000, isi nyata y 60..1925 */
    const aw = area[2] - area[0], ah = area[3] - area[1], F = AS.foot, h = Math.min(ah / ((F.base + 10) / 2000), aw * 2.6), w = h * .625, g = $('#girl');
    const cx = (area[0] + area[2]) / 2, top = area[3] - h * (F.base + 6) / 2000; px(g, [cx - w * F.x / 1250, top, cx - w * F.x / 1250 + w, top + h]);
    const P = AS.plinth, s = h / 2000, p = $('#plinth'); px(p, [P[0] * s, P[1] * s, P[2] * s, P[3] * s]); const tg = $('#tag'); tg.style.left = F.x * s + 'px'; tg.style.top = F.tag * s + 'px'; tg.style.fontSize = Math.max(7, 15 * s) + 'px'; tg.hidden = h < 420;
    $('#toast').style.top = 'auto'; $('#toast').style.bottom = h - h * F.base / 2000 + 10 + 'px'; $('#toast').style.left = w * F.x / 1250 + 'px'; live.size(h);
  }

  function go(id, sel) { tuck(); if (S.cat !== id) { SFX.play('tab'); $('#grid').scrollTop = $('#grid').scrollLeft = 0; } S.cat = id; S.sel = sel || null; grid(); const x = cur().slots.map(s => S.wear[s]).find(Boolean); lcd(x ? ITEM[x.id].n : cur().n); save(); const c = $('#cat-' + id); if (small) { const r = $('#cats'); r.scrollTo({ left: c.offsetLeft - (r.clientWidth - c.offsetWidth) / 2, behavior: still.matches ? 'auto' : 'smooth' }); } }
  function grid() {
    const c = cur(), g = $('#grid'), b = brief(), keep = document.activeElement?.dataset?.id, refocus = () => { if (keep) ($(`#shell [data-id="${keep}"]`) || $('#cat-' + S.cat)).focus({ preventScroll: true }); }; g.textContent = ''; g.classList.toggle('mk', c.id === 'makeup');
    for (const x of CATS) { const k = $('#cat-' + x.id); k.setAttribute('aria-selected', x.id === c.id); k.tabIndex = x.id === c.id ? 0 : -1; k.classList.toggle('full', x.slots.some(s => S.wear[s])); }
    $('#lcdCat').textContent = c.n; $('#fit').hidden = !b || c.id === 'makeup'; $('#fitBox').checked = S.fit;
    if (c.id === 'makeup') { faceGrid(g); $('#dots').textContent = ''; $('#dotName').textContent = 'Lipstik ' + MAKEUP.lip.o.find(o => o[0] === S.makeup.lip)?.[1].toLowerCase(); $('#lcdNum').textContent = ''; return refocus(); }
    let L = inCat(); const all = L.length, hit = i => b && ((i.st[b.main] || 0) >= 2 || (i.st[b.side] || 0) >= 3); if (S.fit && b) L = L.filter(hit);
    for (const i of L) {
      const w = S.wear[i.slot], on = w && w.id === i.id, v = on ? w.v : last[i.id] || i.v[0].k;
      const t = el('button', { className: 'tile' + (on ? ' on' : ''), title: i.n, 'aria-pressed': on, on: { click: () => wear(i.id) } }, pic(c.id, i.id, v), el('span', { textContent: i.n }));
      t.dataset.id = i.id; if (hit(i)) t.append(el('i', { className: 'hit', title: 'Cocok dengan pesan' })); if (on && S.locks.includes(i.slot)) t.insertAdjacentHTML('beforeend', `<svg class="lock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.600">${ICON.lock.replace('#fff', 'currentColor')}</svg>`); g.append(t);
    }
    if (!L.length) g.append(el('p', { className: 'none', textContent: 'Nggak ada yang cocok sama pesan di rak ini. Matikan "Cocok pesan" buat lihat semuanya.' }));
    const now = S.sel && ITEM[S.sel] && c.slots.includes(ITEM[S.sel].slot) && S.wear[ITEM[S.sel].slot]?.id === S.sel ? ITEM[S.sel] : c.slots.map(s => S.wear[s] && ITEM[S.wear[s].id]).find(Boolean);
    $('#lcdNum').textContent = now ? `${String(inCat().indexOf(now) + 1).padStart(2, '0')}/${String(all).padStart(2, '0')}` : `--/${String(all).padStart(2, '0')}`;
    const d = $('#dots'); d.textContent = ''; if (now) { const v = S.wear[now.slot].v; now.v.forEach(x => d.append(el('button', { className: 'dot', 'data-id': 'dot-' + x.k, 'aria-label': x.l, title: x.l, 'aria-pressed': x.k === v, style: `--c:${x.h}`, on: { click: () => x.k !== S.wear[now.slot]?.v && wear(now.id, x.k) } }))); $('#dotName').textContent = now.v.find(x => x.k === v)?.l; } else $('#dotName').textContent = 'Belum ada yang dipakai';
    refocus();
  }
  function faceGrid(g) {
    const sec = (k, n, o, val) => { const r = el('div', { className: 'opts', role: 'group', 'aria-label': n }); o.forEach(x => r.append(k === 'expr' ? el('button', { className: 'btn', 'data-id': k + '-' + x[0], textContent: x[1], 'aria-pressed': x[0] === val, on: { click: () => face(k, x[0]) } }) : el('button', { className: 'dot', 'data-id': k + '-' + x[0], 'aria-label': x[1], title: x[1], 'aria-pressed': x[0] === val, style: `--c:${x[2]}`, on: { click: () => face(k, x[0]) } }))); g.append(el('div', { className: 'face' }, el('h3', { textContent: n }), r)); };
    sec('expr', 'Ekspresi', Object.entries(EXPR), S.expr); for (const k of ['skin', 'iris', 'lid', 'lip', 'brow']) if (MAKEUP[k].o.length) sec(k, MAKEUP[k].n, MAKEUP[k].o, S.makeup[k]);
  }

  /* LCD: nama bergulir per piksel, equalizer = gaya baju */
  let mq = 0, eqv = null, eqT = 0;
  function lcd(t) {
    const s = $('#lcdName'); s.textContent = t; s.style.transform = ''; clearInterval(mq); const over = s.offsetWidth - s.parentNode.clientWidth; if (over > 2 && still.matches) { s.style.transformOrigin = '0 50%'; s.style.transform = `scale(${s.parentNode.clientWidth / s.offsetWidth})`; } if (over <= 2 || still.matches) return; let x = 0, d = 1, w = 26;
    mq = setInterval(() => { if (w-- > 0) return; x += d * 2; if (x >= over + 4 || x <= 0) { d = -d; w = 26; } s.style.transform = `translateX(${-Math.max(0, x)}px)`; }, 45);
  }
  function eq() {
    const c = $('#eq'), g = c.getContext('2d'), b = brief(), ks = Object.keys(STYLES), t = SCORE.spectrum(S.wear); eqv = eqv || ks.map(() => 0); cancelAnimationFrame(eqT);
    (function f() {
      let go = false; g.clearRect(0, 0, 288, 152); g.textAlign = 'center';
      ks.forEach((k, i) => {
        const q = Math.min(1, t[k]) * 11, d = q - eqv[i]; if (Math.abs(d) > .05 && !still.matches) { eqv[i] += d * .22; go = true; } else eqv[i] = q; const x = i * 36, n = Math.round(eqv[i]);
        for (let r = 0; r < 11; r++) { g.fillStyle = r < n ? '#122446' : 'rgba(18,36,70,.13)'; g.fillRect(x + 4, 92 - r * 9, 28, 6); }
        if (!b || (b.main !== k && b.side !== k)) return; const first = ks.findIndex(j => j === b.main || j === b.side) === i;
        g.fillStyle = '#122446'; g.fillRect(x + 1, 102, 34, 6); g.font = small ? '40px Silkscreen' : '24px Silkscreen'; g.fillText(small ? STYLES[k].s : STYLES[k].n, first ? 72 : 216, small ? 144 : 138);
      }); if (go) eqT = requestAnimationFrame(f);
    })();
    c.title = ks.map(k => STYLES[k].n).join(', ');
  }

  async function render(how = 1) {
    S.locks = S.locks.filter(s => S.wear[s]); for (const s in S.wear) last[S.wear[s].id] = S.wear[s].v;
    grid(); eq(); need(); const w = S.wear, n = Object.keys(w).filter(s => s !== 'hair').length, L = SLOT_NAME;
    $('#lcdCol').textContent = n + ' barang dipakai'; $('#tr-undo').setAttribute('aria-disabled', !undo.length); $('#tr-redo').setAttribute('aria-disabled', !redo.length); const ls = lockSlots(); $('#tr-lock').setAttribute('aria-pressed', !!ls.length && ls.every(s => S.locks.includes(s)));
    $('#orb').classList.toggle('ready', !!brief() && ready()); $('#doll').setAttribute('aria-label', 'Rara memakai ' + Object.values(w).map(x => ITEM[x.id].n + ' ' + ITEM[x.id].v.find(v => v.k === x.v).l.toLowerCase()).join(', '));
    save(); await live.set(S, how); combos();
  }
  const ready = () => !!(S.wear.shoes && (S.wear.dress || (S.wear.top && S.wear.bottom)));
  function combos() {
    const n = COMBOS.filter(c => !S.combos.includes(c.id) && c.f(S.wear)); if (!n.length) return; S.combos.push(...n.map(c => c.id)); save();
    if (started) { SFX.play('sparkle'); toast('Kombo rahasia ketemu: ' + n.map(c => c.n).join(' + ')); }
  }

  /* ---------- obrolan ---------- */
  const stars = n => el('span', { className: 'st', role: 'img', 'aria-label': n + ' dari 4 bintang' }, [1, 2, 3, 4].map(i => el('img', { src: 'img/ic/favorites.png', alt: '', className: i <= n ? '' : 'off' })));
  function need() {
    const b = brief(), n = $('#need'); n.textContent = ''; $('#chatTitle').textContent = b ? `${b.nick} - Obrolan` : 'Obrolan'; $('#taskChatT').textContent = b ? b.nick : 'Obrolan';
    if (!b) { n.append(el('p', { style: 'margin:0', textContent: 'Main bebas. Nggak ada nilai. Kalau mau dinilai, ambil pesan di Kotak Masuk.' })); $('#freeBtn').hidden = true; $('#orb span').textContent = 'Foto!'; return; }
    $('#freeBtn').hidden = false; $('#orb span').textContent = 'Jadi!'; const r = SCORE.score(S.wear, b);
    n.append(el('dl', {}, el('dt', { textContent: 'Gaya' }), el('dd', { textContent: `${STYLES[b.main].n}, sedikit ${STYLES[b.side].n}` }), el('dt', { textContent: 'Warna' }), el('dd', { textContent: b.colorN })), el('ul', {}, r.must.map(m => el('li', { className: m.ok ? 'on' : '' }, el('i', { className: 'ck' }), el('span', { textContent: m.n[0].toUpperCase() + m.n.slice(1) }, el('span', { className: 'sr', textContent: m.ok ? ', sudah' : ', belum' }))))));
  }
  function talk(b, fast) {
    const L = $('#chatLog'); chatTimer.forEach(clearTimeout); chatTimer = []; L.textContent = ''; const line = (who, t, me) => { L.append(el('p', {}, el('span', { className: me ? 'me' : 'who', textContent: who + ': ' }), t)); L.scrollTop = 1e5; };
    if (!b) return L.append(el('p', { className: 't', textContent: 'Belum ada pesan yang dibuka.' }));
    b.msg.forEach((m, i) => { if (fast || still.matches) line(b.from, m); else chatTimer.push(setTimeout(() => { line(b.from, m); SFX.play('tick', { g: .7 }); }, 350 + i * 900)); });
    if (!fast) chatTimer.push(setTimeout(() => line('rara', b.me || 'oke, tunggu ya. gw buka lemari dulu', true), 500 + b.msg.length * 900));
  }
  function chat(open, quiet) { $('#chat').classList.toggle('min', !open); $('#taskChat').classList.toggle('on', open); $('#taskChat').classList.remove('new'); $('#taskChat').setAttribute('aria-expanded', open); if (!quiet) SFX.play(open ? 'modal_open' : 'tick'); }
  /* jendela sempit: obrolan mengecil sendiri begitu mulai memilih baju, sekali per pesan */
  let told = false;
  function tuck() { if (told && !small && innerWidth < 1180 && !$('#chat').classList.contains('min')) { const f = $('#chat').contains(document.activeElement); chat(false, true); if (f) $('#taskChat').focus({ preventScroll: true }); } told = false; }
  function take(id) { if (busy) return; told = true; S.brief = id; const b = brief(); close(); S.fit = false; if (b) setWall(b.wall); talk(b); render(0); chat(true, true); if (b) SFX.play('page_swish'); }
  function setWall(id) { S.wall = id; $('#wall').style.backgroundImage = `url(img/wall/${id}.jpg)`; save(); }

  /* ---------- dialog ---------- */
  const D = $('#dlg'); let onClose = null;
  function open(title, nodes, { side, then } = {}) {
    $('#dlgT').textContent = title; $('#dlgB').replaceChildren(...nodes.flat()); D.classList.toggle('side', !!side); D.style.margin = '';
    if (side && !small) { const r = $('#shell').getBoundingClientRect(); D.style.margin = `auto ${Math.max(10, innerWidth - r.right + (r.width - 440) / 2)}px auto auto`; } else if (side) D.style.margin = 'auto auto 8px';
    if (!D.open) { D.showModal(); SFX.play('modal_open', { g: .8 }); SFX.muffle(!side); } $('#dlgB').scrollTop = 0; onClose = then || null;
  }
  function close() { if (D.open) D.close(); }
  D.addEventListener('close', () => { SFX.muffle(false); const f = onClose; onClose = null; f && f(); });
  $('#dlgX').onclick = close; D.addEventListener('click', e => { if (e.target === D && !D.classList.contains('side')) close(); });
  const btn = (t, f, c = '') => el('button', { className: 'btn ' + c, textContent: t, on: { click: f } });

  const V = {
    inbox() {
      open('Kotak Masuk', [el('p', { textContent: 'Pilih satu pesan, dandani Rara sesuai permintaannya, terus pencet tombol oranye Jadi! buat lihat nilainya. Pesan yang sama boleh diulang.' }), el('p', { textContent: 'Titik oranye di rak: gayanya cocok. Kotak gelap di layar: gaya yang diminta.' }), el('ul', { className: 'list' }, BRIEFS.map(b => el('li', {}, el('button', { className: 'item' + (b.id === S.brief ? ' on' : ''), on: { click: () => take(b.id) } }, el('img', { className: 'i', src: `img/st/${b.icon}.png`, alt: '' }), el('span', {}, el('b', { textContent: b.title }), el('small', { textContent: `${b.from}. ${STYLES[b.main].n}, ${b.colorN}` })), S.best[b.id] ? stars(S.best[b.id].s) : el('small', { className: 'st', textContent: 'baru' }))))), el('div', { className: 'row' }, btn('Main bebas saja', () => take(null)))]);
    },
    walls() { open('Wallpaper', [el('div', { className: 'cards' }, WALLS.map(([id, , n]) => el('button', { className: 'card2' + (id === S.wall ? ' on' : ''), 'aria-pressed': id === S.wall, on: { click: e => { setWall(id); SFX.play('page_swish'); D.querySelectorAll('.card2').forEach(x => { x.classList.toggle('on', x === e.currentTarget); x.setAttribute('aria-pressed', x === e.currentTarget); }); } } }, el('img', { src: `img/wall/${id}_t.jpg`, alt: '' }), n)))]); },
    combos() { open('Kombo Rahasia', [el('p', { textContent: `${S.combos.length} dari ${COMBOS.length} ketemu. Kombo muncul sendiri begitu dipakai.` }), el('ul', { className: 'list' }, COMBOS.map(c => { const ok = S.combos.includes(c.id); return el('li', { className: 'item' }, el('img', { className: 'i', src: 'img/ic/favorites.png', alt: '', style: ok ? '' : 'filter:grayscale(1);opacity:.35' }), el('span', {}, el('b', { textContent: ok ? c.n : 'Belum ketemu' }), el('small', { textContent: c.hint }))); }))]); },
    async saves() {
      const box = el('div', { className: 'cards' }); if (!S.saves.length) box.append(el('p', { className: 'none', textContent: 'Lemari simpanan masih kosong. Kalau dandanannya udah pas, pencet tombol gambar disket di bawah rak.' }));
      S.saves.forEach((x, i) => box.append(el('div', { className: 'card2 tall' }, el('img', { src: x.pic || 'img/ic/favorites.png', alt: '' }), el('span', { textContent: x.n }), el('div', { className: 'two' }, btn('Pakai', () => { if (busy) return; const b = snap(); S.wear = structuredClone(x.wear); S.makeup = { ...x.makeup }; S.expr = x.expr; S.stash = null; push(b); close(); SFX.play('hangers', { g: .6 }); lcd(x.n); render(1); }), btn('Hapus', () => { const gone = S.saves.splice(i, 1)[0]; save(); SFX.play('item_remove'); V.saves(); $('#dlgB').prepend(el('p', { className: 'tip', role: 'status' }, `${gone.n} dihapus. `, btn('Batalkan', () => { S.saves.splice(i, 0, gone); save(); V.saves(); $('#dlgX').focus(); }))); $('#dlgB .tip .btn').focus(); })))));
      open('Lemari Simpanan', [box]);
    },
    keys() { const K = [['1 sampai 0', 'pilih kategori'], ['Q dan E', 'kategori sebelum dan sesudah'], ['Panah', 'pindah di dalam rak'], ['Enter', 'pakai atau lepas'], ['Z', 'balik satu langkah'], ['Shift + Z', 'maju lagi'], ['R', 'acak baju'], ['L', 'kunci kategori'], ['S', 'simpan dandanan'], ['P', 'foto stiker'], ['M', 'matikan suara'], ['Esc', 'tutup jendela']]; open('Tombol Pintas', [el('table', { className: 'rc' }, K.map(([a, b]) => el('tr', { style: '--i:0' }, el('td', { textContent: b[0].toUpperCase() + b.slice(1) }), el('td', { textContent: a }))))]); },
    about() { open('Tentang dandan!', [credits()]); },
    reset() { open('Mulai dari awal', [el('h2', { textContent: 'Hapus semuanya?' }), el('p', { textContent: 'Bintang, kombo, sama dandanan simpanan bakal hilang. Nggak bisa dibalikin lagi.' }), el('div', { className: 'row end' }, btn('Batal', close), btn('Hapus semuanya', () => { try { localStorage.removeItem(KEY); } catch { } Object.assign(S, { wear: structuredClone(START), makeup: { ...FACE0 }, expr: 'open', brief: null, cat: 'top', sel: null, locks: [], saves: [], hist: [], best: {}, combos: [], stash: null }); undo = []; redo = []; close(); setWall('rumput'); talk(null); render(0); SFX.play('item_remove'); }))]); },
  };
  function credits() {
    const a = (t, u) => el('a', { href: u, target: '_blank', rel: 'noopener', textContent: t }), d = el('div'); d.append(el('h2', { textContent: 'dandan! Pemutar Lemari' }), el('p', { textContent: 'Versi 2.06. Program ini rekaan. Rara, 24 tahun, penyiar radio, juga rekaan.' }));
    for (const [h, L] of window.CREDITS) { d.append(el('h3', { textContent: h })); L.forEach(([t, u, x]) => d.append(el('p', { style: 'margin:0 0 4px;font-size:13px' }, u ? a(t, u) : t, x ? '. ' + x : ''))); } return d;
  }

  let saving = false;
  async function saveLook() {
    if (saving || busy) return; if (S.saves.length >= 24) { SFX.play('error'); return toast('Lemari simpanan penuh (24). Hapus satu dulu.'); }
    saving = true; const n = brief() ? brief().title : `Dandanan ${1 + Math.max(0, ...S.saves.map(x => +(/^Dandanan (\d+)$/.exec(x.n)?.[1] || 0)))}`, st = { wear: structuredClone(S.wear), makeup: { ...S.makeup }, expr: S.expr }; let pic = '';
    try { const c = await DOLL.shot(st, st.expr, .11), o = el('canvas', { width: 118, height: 210 }), g = o.getContext('2d'); g.fillStyle = '#dfeaf2'; g.fillRect(0, 0, 118, 210); g.drawImage(c, -10, -4); pic = o.toDataURL('image/jpeg', .82); } catch { }
    saving = false;     S.saves.unshift({ n, ...st, pic }); const ok = save(); SFX.play('saved_bell'); lcd('Tersimpan'); toast(ok ? `Disimpan sebagai "${n}".` : 'Disimpan sampai halaman ini ditutup. Browser ini menolak penyimpanan tetap.');
  }

  /* ---------- hasil ---------- */
  let busy = false;
  async function submit() {
    if (busy) return; const b = brief(); if (!b) return openBooth();
    if (!ready()) { SFX.play('error'); const w = S.wear, m = !w.dress && !w.top ? 'atasan' : !w.dress && !w.bottom ? 'bawahan' : 'sepatu'; toast(`Rara belum pakai ${m}.`); return go(m === 'atasan' ? 'top' : m === 'bawahan' ? 'bottom' : 'shoes'); }
    busy = true; const prev = S.best[b.id], ids = Object.values(S.wear).map(x => x.id);
    /* bonus baju baru tetap berlaku waktu pesan yang sama diperbaiki */
    const nw = [...new Set([...(prev?.n || []), ...ids.filter(id => !S.hist.includes(id))])], r = SCORE.score(S.wear, b, new Set(S.hist.filter(id => !nw.includes(id)))); SFX.play('glass_swell', { g: .8 }); if (small) chat(false, true); await new Promise(f => setTimeout(f, still.matches ? 60 : 520));
    $('#flash').classList.remove('go'); void $('#flash').offsetWidth; $('#flash').classList.add('go'); SFX.play('shutter'); SFX.duck();
    const old = S.expr; await live.set({ ...S, expr: r.stars >= 3 ? 'happy' : r.stars === 2 ? 'wink' : 'cool' }, 0); S.hist = [...new Set([...S.hist, ...ids])]; S.best[b.id] = !prev || r.total > prev.t ? { t: r.total, s: r.stars, n: nw } : { ...prev, n: nw }; save();
    await new Promise(f => setTimeout(f, small ? 1300 : 480)); if (r.stars >= 3) { SFX.play('success'); if (r.stars === 4) SFX.play('sparkle_long', { g: .6, d: .35 }); } busy = false;
    const row = (i, n, note, p, m) => el('tr', { style: `--i:${i}` }, el('td', {}, n, el('small', { textContent: note })), el('td', {}, `${p}/${m}`, el('span', { className: 'meter' }, el('i', { style: `width:${100 * p / m}%` }))));
    const tip = r.tip && r.stars < 4 ? { must: () => `Yang belum: ${r.tip.n}. Kalau beres, nambah ${r.tip.gain} poin.`, core: () => 'Lengkapi baju dan sepatunya dulu.', color: () => `Satu barang besar warna ${b.colorN} bisa nambah ${r.tip.gain} poin.`, acc: () => 'Belum ada aksesori. Tambah satu, nilainya 5 poin.', hue: () => `Warnanya kebanyakan. Kurangi jadi tiga warna utama, bisa nambah ${r.tip.gain} poin.`, item: () => `${ITEM[r.tip.id].n} paling jauh dari gaya ${STYLES[b.main].n}. Coba ganti, bisa nambah sampai ${r.tip.gain} poin.` }[r.tip.t]() : null;
    const next = BRIEFS.find(x => !S.best[x.id]) || BRIEFS[(BRIEFS.indexOf(b) + 1) % BRIEFS.length], out = el('output', { textContent: still.matches ? r.total : 0, 'aria-label': `Nilai ${r.total} dari 100` });
    open('Hasil: ' + b.title, [el('div', { className: 'score' }, out, stars(r.stars)), el('p', { className: 'quote' }, el('b', { textContent: b.from + ': ' }), r.stars >= 4 ? b.win : r.stars >= 2 ? b.ok : b.bad),
      el('table', { className: 'rc' }, row(0, 'Gaya', `${STYLES[b.main].n}, sedikit ${STYLES[b.side].n}`, r.style, 50), row(1, 'Warna pesanan', b.colorN, r.color, 15), row(2, 'Warna serasi', r.hues === 0 ? 'Warna netral semua, aman' : r.hues <= 3 ? `${r.hues} warna utama, pas` : `${r.hues} warna utama, kebanyakan`, r.harmony, 5), row(3, 'Syarat', r.must.map(m => (m.ok ? 'Sudah: ' : 'Belum: ') + m.n).join('. '), r.mustPts, 20), row(4, 'Kelengkapan', r.acc ? 'Baju, sepatu, dan aksesori' : 'Belum ada aksesori', r.finish, 10), r.fresh ? el('tr', { style: '--i:5' }, el('td', {}, 'Bonus baju baru', el('small', { textContent: 'Dua barang atau lebih yang belum pernah dinilai' })), el('td', { textContent: '+5' })) : null),
      tip ? el('p', { className: 'tip', textContent: tip }) : null, prev && r.total <= prev.t ? el('p', { className: 'tip', textContent: `Rekor pesan ini masih ${prev.t}.` }) : null,
      el('div', { className: 'row end' }, r.stars < 4 ? btn('Perbaiki', close) : null, btn('Foto stiker', () => { close(); openBooth(); }), btn('Pesan berikutnya', () => { close(); take(next.id); }, 'go'))].filter(Boolean), { side: true, then: () => { S.expr = old; live.set(S, 0); } });
    if (!still.matches) { const t0 = performance.now(); let lastT = 0; (function f() { const t = Math.min(1, (performance.now() - t0) / 900), v = Math.round(r.total * (1 - Math.pow(1 - t, 3))); if (v - lastT > 7) { lastT = v; SFX.play('tick', { g: .4 }); } out.textContent = v; if (t < 1 && D.open) requestAnimationFrame(f); else out.textContent = r.total; })(); }
  }
  function openBooth() { if (busy) return; SFX.play('page_swish'); SFX.music('runway'); BOOTH.open(S, { small, toast, close: () => SFX.music('room') }); }

  /* ---------- menu dan suara ---------- */
  const M = $('#menu'), ML = [['inbox', 'mail-send', 'Kotak Masuk'], ['saves', 'favorites', 'Lemari Simpanan'], ['booth', 'camera-photo', 'Foto Stiker'], ['walls', 'video-display', 'Wallpaper'], ['combos', 'tools-wizard', 'Kombo Rahasia'], 0, ['keys', 'configure', 'Tombol Pintas'], ['about', 'help-about', 'Tentang & Kredit'], ['reset', 'user-trash', 'Mulai dari Awal']];
  const run = k => k === 'booth' ? openBooth() : V[k]();
  ML.forEach(x => M.append(x ? el('button', { role: 'menuitem', on: { click: () => { $('#start').focus(); menu(false); run(x[0]); } } }, el('img', { src: `img/ic/${x[1]}.png`, alt: '' }), x[2]) : el('hr')));
  function menu(o) { M.hidden = !o; $('#start').setAttribute('aria-expanded', o); if (o) { SFX.play('modal_open', { g: .6 }); M.querySelector('button').focus(); } }
  $('#start').onclick = () => menu(M.hidden); const volume = o => { $('#volume').hidden = !o; $('#snd').setAttribute('aria-expanded', o); }; $('#snd').onclick = () => { volume($('#volume').hidden); if (!$('#volume').hidden) $('#vol').focus(); };
  M.addEventListener('keydown', e => { if (e.key === 'Tab') { $('#start').focus(); return menu(false); } const b = [...M.querySelectorAll('button')], i = b.indexOf(document.activeElement); if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); b[(i + (e.key === 'ArrowDown' ? 1 : b.length - 1)) % b.length].focus(); } });
  document.addEventListener('pointerdown', e => { if (!M.hidden && !e.target.closest('#menu,#start')) menu(false); if (!$('#volume').hidden && !e.target.closest('#volume,#snd')) volume(false); });
  function sound() { SFX.vol = S.vol / 100; SFX.muted = S.muted; $('#vol').value = S.vol; $('#snd').classList.toggle('off', S.muted); $('#mute').textContent = S.muted ? 'Nyalakan suara' : 'Matikan suara'; $('#snd').setAttribute('aria-label', S.muted ? 'Suara, mati' : 'Suara'); save(); }
  $('#vol').oninput = e => { S.vol = +e.target.value; S.muted = false; sound(); }; $('#vol').onchange = () => SFX.play('tick'); $('#mute').onclick = () => { S.muted = !S.muted; sound(); };
  document.querySelectorAll('[data-do]').forEach(b => b.addEventListener('click', () => { SFX.play('click'); run(b.dataset.do); }));
  $('#freeBtn').onclick = () => { take(null); $('#chat [data-do=inbox]').focus({ preventScroll: true }); }; $('#volume').addEventListener('keydown', e => { if (e.key === 'Tab' && e.target.id === (e.shiftKey ? 'vol' : 'mute')) { e.preventDefault(); $('#snd').focus(); volume(false); } }); $('#chatMin').onclick = () => { chat(false); $('#taskChat').focus({ preventScroll: true }); }; $('#taskChat').onclick = () => chat($('#chat').classList.contains('min')); $('#taskShell').onclick = () => $('#cat-' + S.cat).focus();
  $('#orb').onclick = submit; $('#fitBox').onchange = e => { S.fit = e.target.checked; SFX.play('tick'); grid(); };
  const show = t => { if (!t) return; const g = $('#grid'), x = t.offsetLeft, y = t.offsetTop; if (small) { if (x < g.scrollLeft || x + t.offsetWidth > g.scrollLeft + g.clientWidth) g.scrollLeft = x - (g.clientWidth - t.offsetWidth) / 2; } else if (y < g.scrollTop) g.scrollTop = y - 10; else if (y + t.offsetHeight > g.scrollTop + g.clientHeight) g.scrollTop = y + t.offsetHeight - g.clientHeight + 12; };
  /* roda mouse di layar kecil: rak dan kategori bergulir ke samping */
  for (const s of ['#grid', '#cats']) $(s).addEventListener('wheel', e => { if (small && !e.deltaX) { e.preventDefault(); e.currentTarget.scrollLeft += e.deltaY * (e.deltaMode ? 30 : 1); } }, { passive: false });
  const SLOTCAT = Object.fromEntries(CATS.flatMap(c => c.slots.map(s => [s, c.id])));
  $('#doll').onclick = e => { const r = e.target.getBoundingClientRect(), p = live.pick(S, (e.clientX - r.left) / r.width * 1250, (e.clientY - r.top) / r.height * 2000); if (p) { const id = S.wear[p].id; go(SLOTCAT[p], id); lcd(ITEM[id].n); show($('#grid').querySelector(`[data-id="${id}"]`)); } };
  document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse' || !started) return; const b = e.target.closest('.tile,.key,.task,#icons button,.dot'); if (b && !b.contains(e.relatedTarget)) SFX.hover(); });

  /* ---------- papan ketik ---------- */
  document.addEventListener('keydown', e => {
    if (!started || e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === 'Escape') { if (!M.hidden) { menu(false); $('#start').focus(); } if (!$('#volume').hidden) { volume(false); $('#snd').focus(); } return; } if (busy || document.querySelector('dialog[open]') || e.target.matches('input[type=text]')) return;
    const k = e.key.toLowerCase(), n = CATS.findIndex(c => c.id === S.cat), T = e.target;
    if (/^\d$/.test(k)) return go(CATS[(+k + 9) % 10].id); if (k === 'q' || k === 'e') return go(CATS[(n + (k === 'e' ? 1 : 9)) % 10].id);
    if (k === 'z') return e.shiftKey ? act.redo() : act.undo(); if (k === 'r') return shuffle(); if (k === 'l') return act.lock(); if (k === 's') return e.repeat ? undefined : saveLook(); if (k === 'p') return openBooth(); if (k === 'm') return $('#mute').click();
    if (!k.startsWith('arrow') || T.matches('input')) return; const step = { arrowdown: 3, arrowup: -3, arrowright: 1, arrowleft: -1 }[k];
    if (T.closest('#cats')) { e.preventDefault(); const j = (n + Math.sign(step) + 10) % 10; if (!small && k === 'arrowright') return $('#grid button')?.focus(); go(CATS[j].id); return $('#cat-' + CATS[j].id).focus(); }
    const t = [...$('#grid').querySelectorAll('button')], i = t.indexOf(T); if (i < 0) { if (T === document.body) { e.preventDefault(); t[0]?.focus(); } return; } e.preventDefault(); const j = i + (small || cur().id === 'makeup' ? Math.sign(step) : step); if (k === 'arrowleft' && !small && i % 3 === 0 && cur().id !== 'makeup') return $('#cat-' + S.cat).focus(); if (t[j]) { t[j].focus({ preventScroll: true }); show(t[j]); }
  });

  /* ---------- mulai ---------- */
  const tick = () => { const d = new Date(), t = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; $('#clock').textContent = t; $('#lcdClock').textContent = t; };
  async function boot() {
    load(); live = DOLL.live($('#doll')); buildShell(); setWall(S.wall); sound(); layout(); addEventListener('resize', () => { clearTimeout(boot.t); boot.t = setTimeout(() => { layout(); live.set(S, 0); }, 90); }); tick(); setInterval(tick, 5000);
    const first = [...new Set([...DOLL.stack(S, S.expr), ...DOLL.stack(S, 'blink')].map(l => l.src)), ...CATS.filter(c => AS.thumbs[c.id]).map(c => `img/t/${c.id}.webp`), 'img/ui/skinA_down.webp', 'img/ui/plinth.webp'], say = ['Menggantung baju', 'Mencari sepatu sebelah', 'Menyetrika denim', 'Memanaskan catokan', 'Siap']; let n = 0;
    const bump = () => { n++; const p = Math.round(100 * n / first.length); $('#pbar').style.width = p + '%'; $('.prog').setAttribute('aria-valuenow', p); $('#ptext').textContent = say[Math.min(4, Math.floor(p / 25))]; };
    await Promise.all([document.fonts.ready.catch(() => { }), ...first.map(s => DOLL.img(s).p.then(bump))]); talk(brief(), true); await render(0); $('#go').disabled = false; $('#go').focus({ preventScroll: true }); document.body.classList.remove('boot');
  }
  $('#go').onclick = e => {
    $('#desk').inert = false; SFX.start(); SFX.play('hangers', { g: .7, d: .1, late: 1500 }); SFX.music('room'); started = true; $('#splash').classList.add('out'); lcd('Halo!'); if (!e.detail) $('#cat-' + S.cat).focus({ preventScroll: true }); if (!S.brief && !Object.keys(S.best).length) setTimeout(() => { if (!S.brief && !document.querySelector('dialog[open]') && M.hidden) V.inbox(); }, 700);
    /* sisanya dimuat pelan-pelan supaya ganti baju langsung jadi */
    const rest = Object.keys(AS.items).map(i => `img/w/${i}.webp`); (async () => { for (let i = 0; i < rest.length; i += 4) await Promise.all(rest.slice(i, i + 4).map(s => DOLL.img(s).p)); })();
  };
  window.DANDAN = { S, render, wear, take, submit, go, V };
  boot();
})();
