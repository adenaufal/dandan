/* Suara: bus musik dan efek terpisah. Tidak ada bunyi sebelum klik pertama. */
const SFX = (() => {
  const N = ['clasp', 'click', 'cloth_1', 'cloth_2', 'cloth_3', 'error', 'glass_swell', 'glass_ting', 'hangers', 'hover', 'item_remove', 'item_select', 'modal_open', 'page_swish', 'saved_bell', 'shutter', 'sparkle', 'sparkle_long', 'success', 'tab', 'tick', 'zipper'];
  const MUS = { room: ['mus_dressing_room.mp3', .25, 80.25], runway: ['mus_runway.mp3', .25, 72.25] };
  let ac, master, mus, fx, low, buf = {}, cur, curName, vol = .7, muted = false, lastHover = 0, want = null;
  async function load(n, f) { if (buf[n]) return buf[n]; return buf[n] = fetch('audio/' + f).then(r => r.arrayBuffer()).then(b => ac.decodeAudioData(b)).catch(() => null); }
  function start() {
    if (ac) { if (ac.state === 'suspended') ac.resume(); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    ac = new C(); master = ac.createGain(); mus = ac.createGain(); fx = ac.createGain(); low = ac.createBiquadFilter(); low.type = 'lowpass'; low.frequency.value = 20000;
    mus.gain.value = .5; fx.gain.value = .9; mus.connect(low); low.connect(master); fx.connect(master); master.connect(ac.destination); level();
    N.forEach(n => load(n, n + '.wav')); if (want) music(want);
  }
  function level() { if (master) master.gain.setTargetAtTime(muted ? 0 : vol * vol, ac.currentTime, .03); }
  async function play(n, { g = 1, r = 1, d = 0, late = 150 } = {}) {
    if (!ac || muted) return; const t0 = performance.now(), b = await load(n, n + '.wav'); if (!b || muted || performance.now() - t0 > late) return;
    const s = ac.createBufferSource(), k = ac.createGain(); s.buffer = b; s.playbackRate.value = r; k.gain.value = g; s.connect(k); k.connect(fx); s.start(ac.currentTime + d);
  }
  function hover() { const t = performance.now(); if (t - lastHover < 70) return; lastHover = t; play('hover', { g: .22, r: .96 + Math.random() * .08 }); }
  function wear(i) {
    const r = .94 + Math.random() * .12;
    if (['bag', 'belt'].includes(i.slot)) return play('clasp', { r }); if (i.slot === 'neck') return play('glass_ting', { g: .6, r });
    if (['face', 'hat', 'held'].includes(i.slot)) return play('item_select', { r });
    if (i.slot === 'outer' || i.id === 't_vest' || i.boot) play('zipper', { g: .7, r });
    play('cloth_' + (1 + Math.floor(Math.random() * 3)), { r });
  }
  async function music(n) {
    want = n; if (!ac || curName === n) return; curName = n; const [f, a, b] = MUS[n], B = await load(n, f); if (!B || curName !== n) return;
    const s = ac.createBufferSource(), k = ac.createGain(), t = ac.currentTime; s.buffer = B; s.loop = true; s.loopStart = a; s.loopEnd = b; k.gain.setValueAtTime(0, t); k.gain.linearRampToValueAtTime(1, t + 1.2); s.connect(k); k.connect(mus); s.start(t, a);
    if (cur) { cur.k.gain.cancelScheduledValues(t); cur.k.gain.setValueAtTime(cur.k.gain.value, t); cur.k.gain.linearRampToValueAtTime(0, t + 1.2); cur.s.stop(t + 1.3); } cur = { s, k };
  }
  const muffle = on => low && low.frequency.setTargetAtTime(on ? 900 : 20000, ac.currentTime, .12);
  function duck() { if (!ac) return; const t = ac.currentTime; mus.gain.setTargetAtTime(.3, t, .03); mus.gain.setTargetAtTime(.5, t + 1.4, .4); }
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume(); });
  return { start, play, hover, wear, music, muffle, duck, get vol() { return vol; }, set vol(v) { vol = v; level(); }, get muted() { return muted; }, set muted(v) { muted = v; level(); } };
})();
