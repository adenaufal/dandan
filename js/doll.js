/* Menyusun boneka dari lapisan render. Kanvas acuan 1250 x 2000. */
const DOLL = (() => {
  const CW = 1250, CH = 2000, cache = new Map();
  let S = 1;
  function img(src) {
    let c = cache.get(src);
    if (!c) {
      const im = new Image(); im.decoding = 'async';
      c = { im, ok: false, p: new Promise(r => { im.onload = () => { c.ok = true; r(im); }; im.onerror = () => { cache.delete(src); r(null); }; }) };
      im.src = src; cache.set(src, c);
    }
    return c;
  }
  const A = () => window.ASSET;
  const url = n => 'img/w/' + n + '.webp';

  /* daftar lapisan dari belakang ke depan */
  function stack(s, expr) {
    const w = s.wear, L = [], at = A(), m = s.makeup;
    const add = (name, box, o = {}) => { if (name && box) L.push({ src: url(name), box, ...o }); };
    /* setiap barang punya satu lembar: semua warna berjajar, lalu bayangannya */
    const part = (id, v, o) => { const g = at.items[id]; if (!g) return; const w = g.box[2] - g.box[0], i = Math.max(0, g.v.indexOf(v)); add(id, g.box, { r: [i * (w + 4), 0, w, g.box[3] - g.box[1]], sh: g.sh && { box: g.sh, r: g.shr }, ...o }); };
    const f = (n, a) => { const F = at.face, i = F.p[n], w = F.box[2] - F.box[0], h = F.box[3] - F.box[1]; if (i != null) add('face', F.box, { r: [i % F.c * w, Math.floor(i / F.c) * h, w, h] }); };
    const item = (slot, o = {}) => {
      const x = w[slot]; if (!x) return;
      part(x.id, x.v, { drop: 1, slot, ...o });
    };
    const hair = w.hair; if (hair) part(hair.id + '_b', hair.v, { slot: 'hair' });
    if (!w.shoes) add('riser', at.riser);
    add('base_' + m.skin, [0, 0, CW, CH]);
    const rain = w.outer && w.outer.id === 'o_rain', GAP = [560, 895, 105, 200]; if (rain) part('o_rain', w.outer.v, { sh: null, only: GAP });
    f('f_lid_' + m.lid);
    f(`f_brow_${expr === 'cool' ? 'cool' : 'normal'}_${m.brow}`);
    f(expr === 'happy' || expr === 'blink' ? `f_eye_${expr}_cokelat` : `f_eye_${expr}_${m.iris}`);
    f(`f_lip_${{ happy: 'grin', wink: 'grin', cool: 'pout', look: 'oh' }[expr === 'blink' ? s.expr : expr] || 'smile'}_${m.lip}`);
    const leg = w.bottom && ITEM[w.bottom.id].leg, wide = leg === 'wide', slim = leg === 'slim';
    const clip = wide ? { clip: at.wideClip[w.bottom.id] || 1560 } : {};
    const sock = w.socks && ITEM[w.socks.id], over = sock && sock.over;
    if (!w.top && !w.dress) part('base_top', 'putih'); if (!w.bottom && !w.dress) part('base_bot', 'putih');
    const boot = w.shoes && ITEM[w.shoes.id].boot;
    const slip = w.dress && w.dress.id === 'd_slip' ? { poly: [[0, 1178], [453, 1178], [453, 1000], [764, 1000], [768, 1288], [CW, 1288], [CW, CH], [0, CH]] } : {};
    const cut = !slim ? 0 : sock && !over ? 1140 : sock && w.socks.id === 'l_loose' ? 1290 : over ? 1330 : boot ? (w.shoes.id === 's_gogo' ? 1330 : 1470) : 0;
    if (slim) item('bottom', { ...slip, ...(cut ? { cut } : {}) });
    if (!over) item('socks', clip);
    item('shoes', clip);
    if (over) item('socks', clip);
    if (!slim) item('bottom', slip);
    /* lengan yang lebih lebar daripada jaket dipotong mengikuti jaket */
    const M = at.mask, mi = w.outer && M ? M.p[w.outer.id] : null, under = mi == null ? {} : { mask: { src: url('clip'), box: M.box, r: [mi * M.w, 0, M.w, M.h] } };
    item('dress', under.mask ? { mask: { ...under.mask, keep: 890 } } : {}); item('top', { ...under, patch: w.outer && w.outer.id === 'o_puffer' && w.top && { t_tube: [483, 748, 48, 26, 483, 722], t_camis: [483, 750, 48, 26, 483, 724], t_distro: [512, 722, 25, 26, 488, 722] }[w.top.id] }); item('belt'); item('outer', rain ? { skip: GAP } : {}); item('neck'); item('bag'); item('held');
    const open = !hair || ['h_kuncir', 'h_cepol'].includes(hair.id), LX = w.face && (w.face.id === 'a_shield' ? [505, 235] : [545, 178]);
    if (hair) part(hair.id + '_f', hair.v, { drop: 1, slot: 'hair' });
    if (w.face) item('face', open ? {} : { only: [LX[0], 0, LX[1], CH] }); item('hat');
    return L;
  }
  const need = L => Promise.all(L.flatMap(l => l.mask ? [l.src, l.mask.src] : [l.src]).map(s => img(s).p));
  /* satu lapisan yang sudah dipotong topeng, pada ukurannya sendiri */
  function masked(im, r, box, m) {
    const c = document.createElement('canvas'), g = c.getContext('2d'), k = cache.get(m.src), q = r[2] / (box[2] - box[0]); c.width = r[2]; c.height = r[3]; g.drawImage(im, ...r, 0, 0, r[2], r[3]);
    if (k && k.ok) { g.globalCompositeOperation = 'destination-in'; g.drawImage(k.im, ...m.r, (m.box[0] - box[0]) * q, (m.box[1] - box[1]) * q, (m.box[2] - m.box[0]) * q, (m.box[3] - m.box[1]) * q); if (m.keep) { const y = Math.max(0, Math.round((m.keep - box[1]) * r[3] / (box[3] - box[1]))); g.globalCompositeOperation = 'source-over'; g.clearRect(0, y, r[2], r[3] - y); g.drawImage(im, r[0], r[1] + y, r[2], r[3] - y, 0, y, r[2], r[3] - y); } }
    return c;
  }

  function paint(ctx, L, s) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height); ctx.setTransform(s, 0, 0, s, 0, 0);
    ctx.imageSmoothingQuality = 'high';
    for (const l of L) {
      const c = cache.get(l.src); if (!c || !c.ok) continue;
      const [x, y, X, Y] = l.box, w = X - x, h = Y - y, r0 = l.r || [0, 0, c.im.naturalWidth, c.im.naturalHeight], pic = l.mask ? masked(c.im, r0, l.box, l.mask) : c.im, r = l.mask ? [0, 0, r0[2], r0[3]] : r0;
      ctx.save();
      if (l.clip) { ctx.beginPath(); ctx.rect(0, l.clip, CW, CH - l.clip); ctx.clip(); }
      if (l.only) { ctx.beginPath(); ctx.rect(...l.only); ctx.clip(); }
      if (l.skip) { ctx.beginPath(); ctx.rect(0, 0, CW, CH); ctx.rect(...l.skip); ctx.clip('evenodd'); }
      if (l.cut) { ctx.beginPath(); ctx.rect(0, 0, CW, l.cut); ctx.clip(); }
      if (l.poly) { ctx.beginPath(); l.poly.forEach(p => ctx.lineTo(...p)); ctx.clip(); }
      if (l.sh) { ctx.globalCompositeOperation = 'source-atop'; const b = l.sh.box, q = l.mask ? masked(c.im, l.sh.r, b, l.mask) : c.im; ctx.drawImage(q, ...(l.mask ? [0, 0, l.sh.r[2], l.sh.r[3]] : l.sh.r), b[0], b[1], b[2] - b[0], b[3] - b[1]); }
      if (l.drop) { /* bayangan antarbaju: hanya jatuh di atas yang sudah tergambar */
        ctx.globalCompositeOperation = 'source-atop'; ctx.shadowColor = 'rgba(24,12,34,.42)'; ctx.shadowBlur = 13 * s; ctx.shadowOffsetX = 5000 + 4 * s; ctx.shadowOffsetY = 9 * s;
        ctx.drawImage(pic, ...r, x - 5000 / s, y, w, h); ctx.shadowColor = 'transparent';
      }
      ctx.globalCompositeOperation = 'source-over'; ctx.drawImage(pic, ...r, x, y, w, h); if (l.patch) { const [a, b, c, d, e, f] = l.patch; ctx.drawImage(pic, r[0] + a - x, r[1] + b - y, c, d, e, f, c, d); } ctx.restore();
    }
  }
  const mk = s => { const c = document.createElement('canvas'); c.width = Math.round(CW * s); c.height = Math.round(CH * s); return c; };

  /* gambar satu pose ke kanvas baru (untuk foto dan daftar simpanan) */
  async function shot(state, expr = state.expr, s = 1) { const L = stack(state, expr); await need(L); const c = mk(s); paint(c.getContext('2d'), L, s); return c; }

  /* boneka hidup di layar: menyimpan bingkai buka mata dan kedip */
  function live(canvas) {
    const ctx = canvas.getContext('2d'); let A0, B0, prev, job = 0, t0 = 0, dir = 1, raf = 0, blinkOn = false, still = matchMedia('(prefers-reduced-motion: reduce)');
    function size(cssH) { const d = Math.min(window.devicePixelRatio || 1, 2); S = Math.min(1, Math.max(.3, cssH * d / CH)); canvas.width = Math.round(CW * S); canvas.height = Math.round(CH * S); A0 = B0 = prev = null; }
    function draw() {
      if (!A0) return; const f = blinkOn && B0 ? B0 : A0; ctx.clearRect(0, 0, canvas.width, canvas.height);
      const t = prev ? Math.min(1, (performance.now() - t0) / 170) : 1;
      if (t >= 1) { prev = null; ctx.globalAlpha = 1; ctx.drawImage(f, 0, 0); return; }
      const e = 1 - Math.pow(1 - t, 3);
      if (dir > 0) { ctx.globalAlpha = 1; ctx.drawImage(prev, 0, 0); ctx.globalAlpha = e; ctx.drawImage(f, 0, -10 * S * (1 - e)); }
      else { ctx.globalAlpha = 1; ctx.drawImage(f, 0, 0); ctx.globalAlpha = 1 - e; ctx.drawImage(prev, 0, 0); }
      ctx.globalAlpha = 1; raf = requestAnimationFrame(draw);
    }
    async function set(state, how = 1) {
      const id = ++job, L = stack(state, state.expr), K = stack(state, 'blink'); await need([...L, ...K]); if (id !== job) return false;
      const a = mk(S), b = mk(S); paint(a.getContext('2d'), L, S); paint(b.getContext('2d'), K, S);
      prev = still.matches || !A0 || !how ? null : A0; dir = how; A0 = a; B0 = state.expr === 'happy' ? a : b; t0 = performance.now(); cancelAnimationFrame(raf); draw(); return true;
    }
    (function loop() { setTimeout(() => { if (A0 && !document.hidden && !still.matches) { blinkOn = true; draw(); setTimeout(() => { blinkOn = false; draw(); }, 130); } loop(); }, 2600 + Math.random() * 3600); })();
    /* barang teratas di titik yang diklik */
    function pick(state, px, py) {
      const L = stack(state, state.expr).filter(l => l.slot).reverse(), c = document.createElement('canvas'); c.width = c.height = 1; const g = c.getContext('2d', { willReadFrequently: true });
      for (const l of L) { const [x, y, X, Y] = l.box; if (px < x || px > X || py < y || py > Y || (l.clip && py < l.clip) || (l.cut && py > l.cut)) continue; const q = cache.get(l.src); if (!q || !q.ok) continue; g.clearRect(0, 0, 1, 1); g.drawImage(q.im, l.r[0] + px - x, l.r[1] + py - y, 1, 1, 0, 0, 1, 1); let a = 255; try { a = g.getImageData(0, 0, 1, 1).data[3]; } catch { } if (a > 40) return l.slot; }
      return null;
    }
    return { set, size, pick, get scale() { return S; } };
  }
  return { live, shot, stack, need, img, CW, CH };
})();
