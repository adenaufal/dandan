/* Penilaian 100 poin. Semua angka ini tampil ke pemain, tidak ada poin acak. */
(function (g) {
  const D = typeof module !== 'undefined' ? require('./data.js') : { ITEM, BRIEFS, MUST, NEUTRAL, STYLES };
  const WT = { dress: 4, top: 2, bottom: 2, shoes: 1.5, hair: 1.5, outer: 1, socks: .5, bag: .5, held: .5, neck: .5, belt: .5, face: .5, hat: .5 };
  const M = { 3: 1, 2: .7, 1: .3 };
  const ACC = ['bag', 'held', 'neck', 'belt', 'face', 'hat'];
  const list = w => Object.entries(w).filter(([, x]) => x && D.ITEM[x.id]).map(([slot, x]) => { const i = D.ITEM[x.id]; return { slot, i, fam: (i.v.find(v => v.k === x.v) || i.v[0]).f }; });
  /* 0..1 untuk tiap gaya, dipakai equalizer */
  function spectrum(w) {
    const L = list(w), t = L.reduce((a, x) => a + WT[x.slot], 0) || 1, o = {};
    for (const s in D.STYLES) o[s] = L.reduce((a, x) => a + WT[x.slot] * (M[x.i.st[s]] || 0), 0) / Math.max(t, 6);
    return o;
  }
  function score(w, b, history = new Set()) {
    const L = list(w), r = { items: [], total: 0 };
    let sw = 0, sm = 0;
    for (const x of L) {
      const a = M[x.i.st[b.main]] || 0, c = (M[x.i.st[b.side]] || 0) * .75, m = Math.max(a, c, .05), k = WT[x.slot];
      sw += k; sm += k * m; r.items.push({ id: x.i.id, slot: x.slot, m, k, hit: a >= c && a ? b.main : c ? b.side : null });
    }
    const core = !!(w.dress || (w.top && w.bottom));
    r.style = Math.round(50 * sm / Math.max(sw, 7));
    const big = L.filter(x => ['top', 'bottom', 'dress', 'outer', 'shoes'].includes(x.slot) && b.color.includes(x.fam)).length;
    const small = L.filter(x => [...ACC, 'socks', 'hair'].includes(x.slot) && b.color.includes(x.fam)).length;
    r.color = big || small >= 2 ? 15 : small ? 7 : 0;
    const hues = new Set(L.filter(x => x.slot !== 'hair' && !D.NEUTRAL.has(x.fam)).map(x => x.fam)).size;
    r.hues = hues; r.harmony = !core ? 0 : hues <= 3 ? 5 : hues === 4 ? 3 : 0;
    r.must = b.must.map(k => { const q = D.MUST[k], n = L.filter(x => q.f(x.i)).length; return { k, n: q.n, ok: n >= (q.count || 1) }; });
    r.mustPts = r.must.filter(x => x.ok).length * 10;
    const acc = L.filter(x => ACC.includes(x.slot)).length;
    r.acc = acc; r.finish = (core && w.shoes ? 5 : 0) + (acc >= 1 ? 5 : 0);
    r.fresh = L.filter(x => x.slot !== 'hair' && !history.has(x.i.id)).length >= 2 ? 5 : 0;
    r.total = Math.min(100, r.style + r.color + r.harmony + r.mustPts + r.finish + r.fresh);
    r.stars = r.total >= 85 ? 4 : r.total >= 70 ? 3 : r.total >= 50 ? 2 : 1;
    /* satu saran yang jelas: ganti barang dengan kerugian terbesar */
    const miss = r.must.find(x => !x.ok), match = i => Math.max(M[i.st[b.main]] || 0, (M[i.st[b.side]] || 0) * .75, .05);
    const low = r.items.map(x => ({ ...x, gain: Math.round(50 * x.k * (Math.max(...Object.values(D.ITEM).filter(i => i.slot === x.slot).map(match)) - x.m) / Math.max(sw, 7)) })).filter(x => x.gain > 0).sort((p, q) => q.gain - p.gain)[0];
    r.tip = miss ? { t: 'must', n: miss.n, gain: 10 } : !core || !w.shoes ? { t: 'core', gain: 5 } : r.color < 15 ? { t: 'color', gain: 15 - r.color } : !acc ? { t: 'acc', gain: 5 } : low ? { t: 'item', id: low.id, slot: low.slot, gain: low.gain } : r.harmony < 5 ? { t: 'hue', gain: 5 - r.harmony } : null;
    return r;
  }
  const api = { score, spectrum, WT, ACC };
  if (typeof module !== 'undefined') module.exports = api; else g.SCORE = api;
})(typeof window !== 'undefined' ? window : globalThis);
