/* Isi lemari, brief, kombo rahasia. Semua teks yang dibaca pemain ada di sini atau di index.html. */
const STYLES = {
  cyber:   { n: 'Cyber',   s: 'CY' },
  popstar: { n: 'Popstar', s: 'PO' },
  mcbling: { n: 'McBling', s: 'BL' },
  gyaru:   { n: 'Gyaru',   s: 'GY' },
  decora:  { n: 'Decora',  s: 'DE' },
  skate:   { n: 'Skate',   s: 'SK' },
  aero:    { n: 'Aero',    s: 'AE' },
  lokal:   { n: 'Lokal',   s: 'LO' },
};
const FAMILIES = {
  pink: 'pink', merah: 'merah', oranye: 'oranye', kuning: 'kuning', hijau: 'hijau', biru: 'biru',
  ungu: 'ungu', cokelat: 'cokelat', hitam: 'hitam', putih: 'putih', perak: 'perak', emas: 'emas', denim: 'denim',
};
/* warna netral tidak dihitung saat menilai keserasian */
const NEUTRAL = new Set(['hitam', 'putih', 'perak', 'emas', 'denim', 'cokelat']);

const CATS = [
  { id: 'top',   n: 'Atasan',   slots: ['top'] },
  { id: 'bottom',n: 'Bawahan',  slots: ['bottom'] },
  { id: 'dress', n: 'Dress',    slots: ['dress'] },
  { id: 'outer', n: 'Luaran',   slots: ['outer'] },
  { id: 'shoes', n: 'Sepatu',   slots: ['shoes'] },
  { id: 'socks', n: 'Kaus kaki',slots: ['socks'] },
  { id: 'bag',   n: 'Tas & HP', slots: ['bag', 'held'] },
  { id: 'acc',   n: 'Aksesori', slots: ['neck', 'belt', 'face', 'hat'] },
  { id: 'hair',  n: 'Rambut',   slots: ['hair'] },
  { id: 'makeup',n: 'Muka',     slots: [] },
];
const SLOT_NAME = { top: 'Atasan', bottom: 'Bawahan', dress: 'Dress', outer: 'Luaran', shoes: 'Sepatu', socks: 'Kaus kaki', bag: 'Tas', held: 'Gadget', neck: 'Leher', belt: 'Ikat pinggang', face: 'Kacamata', hat: 'Kepala', hair: 'Rambut' };

/* id, slot, nama, varian [kunci, label, hex, keluarga warna], gaya (kekuatan 1-3), bahan, bendera */
const I = (id, slot, n, v, st, mat = [], x = {}) => ({ id, slot, n, v: v.map(([k, l, h, f]) => ({ k, l, h, f })), st, mat, ...x });
const ITEMS = [
  I('t_baby', 'top', 'Kaus Kupu-Kupu', [['pink', 'Pink', '#FFC1DA', 'pink'], ['biru', 'Biru langit', '#BFE8FF', 'biru'], ['putih', 'Putih', '#FFFFFF', 'putih']], { mcbling: 3, aero: 2, gyaru: 1 }, ['cotton']),
  I('t_halter', 'top', 'Halter Sapu Tangan', [['perak', 'Perak', '#C9D3DE', 'perak'], ['emas', 'Emas', '#E3C27A', 'emas'], ['lilac', 'Lilac', '#A98BFF', 'ungu']], { popstar: 3, cyber: 2, mcbling: 1 }, ['shiny']),
  I('t_tube', 'top', 'Kemben Rib', [['pink', 'Pink', '#FF4F9E', 'pink'], ['putih', 'Putih', '#FFFFFF', 'putih'], ['lime', 'Lime', '#A6E22E', 'hijau']], { mcbling: 2, popstar: 2, gyaru: 1 }, ['knit']),
  I('t_camis', 'top', 'Tank Top Dobel', [['kuning', 'Kuning', '#F2D94E', 'kuning'], ['koral', 'Koral', '#E77A86', 'merah'], ['cokelat', 'Mint cokelat', '#7FD1B9', 'hijau']], { gyaru: 3, aero: 2, lokal: 2 }, ['cotton']),
  I('t_bell', 'top', 'Blus Lonceng', [['krem', 'Krem', '#FFF7E8', 'putih'], ['hijau', 'Hijau lumut', '#6B8E5A', 'hijau']], { aero: 3, lokal: 2 }, ['cotton']),
  I('t_vest', 'top', 'Rompi Vinil', [['putih', 'Putih', '#F4F7FA', 'putih'], ['hitam', 'Hitam', '#111318', 'hitam'], ['merah', 'Merah', '#D8122F', 'merah']], { cyber: 3, popstar: 2 }, ['shiny']),
  I('t_corset', 'top', 'Korset Mawar', [['krem', 'Krem', '#EBDCD8', 'putih'], ['hitam', 'Hitam', '#1A1A1F', 'hitam']], { gyaru: 3, popstar: 2 }, ['shiny']),
  I('t_distro', 'top', 'Kaus Distro Robot', [['gelap', 'Arang', '#2B2B2B', 'hitam'], ['marun', 'Marun', '#7B1E28', 'merah'], ['hijau', 'Hijau botol', '#3E5C50', 'hijau']], { lokal: 3, skate: 3 }, ['cotton']),
  I('t_tie', 'top', 'Tank + Dasi Miring', [['merah', 'Dasi merah', '#C8102E', 'merah'], ['ungu', 'Dasi ungu', '#5B2C83', 'ungu']], { skate: 3, lokal: 1, popstar: 1 }, ['cotton'], { tie: 1 }),
  I('t_mesh', 'top', 'Manset Jaring', [['biru', 'Biru listrik', '#1B2A6B', 'biru'], ['ungu', 'Ungu', '#3A0F3F', 'ungu']], { cyber: 3, skate: 1, decora: 1 }, ['clear']),

  I('o_puffer', 'outer', 'Jaket Puffer', [['perak', 'Perak', '#C8D2DC', 'perak'], ['putih', 'Putih', '#F0F4F8', 'putih'], ['magenta', 'Magenta', '#BF307C', 'pink']], { cyber: 3, popstar: 2, mcbling: 1, gyaru: 1 }, ['shiny', 'fluffy']),
  I('o_velour', 'outer', 'Hoodie Beludru', [['pink', 'Pink', '#F58FB8', 'pink'], ['ungu', 'Plum', '#5B2A6E', 'ungu'], ['tosca', 'Tosca', '#7FD1D8', 'biru']], { mcbling: 3, gyaru: 1 }, ['fluffy']),
  I('o_denim', 'outer', 'Jaket Jins Crop', [['krem', 'Putih tulang', '#F2EEE6', 'putih'], ['biru', 'Biru', '#7F9FC0', 'denim'], ['pink', 'Pink', '#F7A9C4', 'pink']], { mcbling: 2, lokal: 2, gyaru: 2 }, ['denim']),
  I('o_track', 'outer', 'Jaket Ombak', [['biru', 'Biru', '#1D4ED8', 'biru'], ['merah', 'Merah', '#C81E3A', 'merah'], ['hijau', 'Hijau', '#1E7F5C', 'hijau']], { lokal: 3, skate: 2 }, ['shiny']),
  I('o_rain', 'outer', 'Jas Hujan Bening', [['biru', 'Bening biru', '#1EA7FF', 'biru'], ['pink', 'Bening pink', '#FF4FA0', 'pink']], { aero: 3, cyber: 2, decora: 2 }, ['clear', 'shiny']),

  I('b_flare', 'bottom', 'Jins Cutbray', [['biru', 'Biru', '#2F5688', 'denim'], ['gelap', 'Indigo', '#1D2A44', 'denim'], ['putih', 'Putih', '#DFE3E4', 'putih']], { mcbling: 3, lokal: 3, popstar: 1 }, ['denim'], { leg: 'wide' }),
  I('b_velour', 'bottom', 'Celana Beludru', [['pink', 'Pink', '#F58FB8', 'pink'], ['ungu', 'Plum', '#5B2A6E', 'ungu'], ['tosca', 'Tosca', '#7FD1D8', 'biru']], { mcbling: 3, gyaru: 1 }, ['fluffy'], { leg: 'wide' }),
  I('b_cargo', 'bottom', 'Kargo Parasut', [['hijau', 'Hijau', '#9AA58A', 'hijau'], ['perak', 'Perak', '#C9CED6', 'perak'], ['oranye', 'Oranye', '#FF7A3D', 'oranye']], { cyber: 2, skate: 3, popstar: 2 }, ['shiny'], { leg: 'wide' }),
  I('b_capri', 'bottom', 'Legging Capri', [['putih', 'Putih', '#FFFFFF', 'putih'], ['hitam', 'Hitam', '#1A1A1E', 'hitam'], ['zebra', 'Zebra', '#E8E8E8', 'hitam']], { aero: 2, lokal: 2, decora: 1 }, ['cotton'], { leg: 'slim' }),
  I('b_shorts', 'bottom', 'Celana Pendek Lipat', [['krem', 'Krem', '#F6F0EA', 'putih'], ['denim', 'Denim', '#7FA3C7', 'denim']], { gyaru: 3, mcbling: 2, aero: 1 }, ['cotton'], { leg: 'short', belted: 1 }),
  I('b_skinny', 'bottom', 'Jins Pensil', [['hitam', 'Hitam', '#2A2C33', 'hitam'], ['merah', 'Merah', '#B0122D', 'merah']], { skate: 3, lokal: 2 }, ['denim'], { leg: 'slim' }),
  I('b_vinyl', 'bottom', 'Rok Mini Vinil', [['hitam', 'Hitam', '#101216', 'hitam'], ['putih', 'Putih', '#E9EDF2', 'putih'], ['pink', 'Pink', '#FF3B7F', 'pink']], { cyber: 3, popstar: 2 }, ['shiny'], { leg: 'skirt' }),
  I('b_tartan', 'bottom', 'Rok Tartan Rantai', [['merah', 'Merah', '#B3122B', 'merah'], ['pink', 'Pink', '#FF4FA0', 'pink'], ['hijau', 'Hijau', '#4C7A34', 'hijau']], { skate: 3, gyaru: 2, decora: 2 }, ['cotton'], { leg: 'skirt' }),
  I('b_mini', 'bottom', 'Rok Jins Brodol', [['biru', 'Biru pudar', '#7FA3C7', 'denim'], ['putih', 'Putih', '#F4F4EF', 'putih']], { mcbling: 3, aero: 1, gyaru: 2, lokal: 1 }, ['denim'], { leg: 'skirt' }),
  I('b_bubble', 'bottom', 'Rok Balon', [['hitam', 'Hitam', '#2B2B33', 'hitam'], ['pink', 'Pink', '#F7B6CF', 'pink'], ['tosca', 'Tosca', '#59C1D9', 'biru']], { aero: 3, decora: 2, gyaru: 1 }, ['shiny'], { leg: 'skirt' }),

  I('d_hound', 'dress', 'Babydoll Houndstooth', [['hijau', 'Hijau', '#6D9F78', 'hijau'], ['koral', 'Koral', '#D65A4A', 'merah'], ['biru', 'Biru', '#3F78C4', 'biru']], { aero: 3, gyaru: 2, decora: 1 }, ['cotton']),
  I('d_chrome', 'dress', 'Dress Krom', [['perak', 'Perak', '#D3DCE5', 'perak'], ['es', 'Biru es', '#B8E3F2', 'biru']], { cyber: 3, popstar: 3 }, ['shiny', 'metal']),
  I('d_slip', 'dress', 'Slip Dress Satin', [['lilac', 'Lilac', '#C7B8F0', 'ungu'], ['mint', 'Mint', '#9ED3C9', 'hijau'], ['gelap', 'Anggur', '#2B1735', 'ungu']], { popstar: 3, mcbling: 1, cyber: 1 }, ['shiny']),
  I('d_tunic', 'dress', 'Tunik Lingkaran', [['tosca', 'Tosca', '#35B5C9', 'biru'], ['oranye', 'Oranye', '#F58A3C', 'oranye'], ['hijau', 'Hijau', '#8DC63F', 'hijau']], { aero: 3, lokal: 2 }, ['cotton'], { belted: 1 }),

  I('s_sneak', 'shoes', 'Sneaker Tebal', [['pink', 'Pink', '#F0338F', 'pink'], ['putih', 'Putih', '#FFFFFF', 'putih'], ['hitam', 'Hitam', '#111111', 'hitam']], { lokal: 3, popstar: 2, cyber: 1, decora: 2, skate: 2 }, [], { chunky: 1 }),
  I('s_buckle', 'shoes', 'Bot Gesper', [['hitam', 'Hitam', '#17171B', 'hitam'], ['putih', 'Putih', '#EDF1F5', 'putih']], { skate: 3, decora: 3, cyber: 2 }, ['shiny'], { chunky: 1, boot: 1 }),
  I('s_gogo', 'shoes', 'Bot Gogo Vinil', [['putih', 'Putih', '#F7F9FB', 'putih'], ['pink', 'Pink', '#F6A5C6', 'pink'], ['perak', 'Perak', '#C9D3DE', 'perak']], { cyber: 3, popstar: 3, gyaru: 2 }, ['shiny'], { chunky: 1, boot: 1 }),
  I('s_fur', 'shoes', 'Bot Bulu', [['cokelat', 'Cokelat', '#C79A6B', 'cokelat'], ['pink', 'Pink', '#F4A8C6', 'pink'], ['gelap', 'Kopi', '#3B2B25', 'cokelat']], { mcbling: 3, gyaru: 2, aero: 1 }, ['fluffy'], { boot: 1 }),
  I('s_mule', 'shoes', 'Sandal Bening', [['biru', 'Bening', '#DDF2FF', 'biru'], ['pink', 'Pink emas', '#FFD3E6', 'pink']], { mcbling: 2, popstar: 3, aero: 2 }, ['clear', 'shiny']),
  I('s_tstrap', 'shoes', 'Sepatu T-Strap', [['merah', 'Merah', '#D5404D', 'merah'], ['hitam', 'Hitam', '#1C1C1C', 'hitam'], ['kuning', 'Kuning', '#F0C23C', 'kuning']], { aero: 3, gyaru: 2, lokal: 1, decora: 1 }, ['shiny'], { chunky: 1 }),

  I('l_loose', 'socks', 'Kaus Kaki Melorot', [['putih', 'Putih', '#F8F8F8', 'putih'], ['pink', 'Pink', '#FFD6E6', 'pink']], { gyaru: 3 }, ['knit'], { over: 1 }),
  I('l_warm', 'socks', 'Leg Warmer', [['lime', 'Lime', '#C5FB7E', 'hijau'], ['koral', 'Koral', '#E84955', 'merah'], ['biru', 'Biru', '#46D7FF', 'biru']], { decora: 3, aero: 2, skate: 1, cyber: 1 }, ['knit'], { over: 1 }),
  I('l_knee', 'socks', 'Kaus Kaki Panjang', [['hitam', 'Hitam', '#15151A', 'hitam'], ['pink', 'Garis pink', '#FF4FA0', 'pink'], ['pelangi', 'Pelangi', '#FFD23F', 'kuning']], { decora: 3, lokal: 2, skate: 2, gyaru: 1 }, ['knit']),

  I('a_bag', 'bag', 'Tas Baguette', [['marun', 'Bulu marun', '#8E1530', 'merah'], ['pink', 'Satin pink', '#F4A8C6', 'pink'], ['perak', 'Perak', '#C9D3DE', 'perak']], { mcbling: 3, popstar: 2, gyaru: 1 }, ['shiny'], { hand: 1 }),
  I('a_msgr', 'bag', 'Tas Selempang Distro', [['gelap', 'Arang', '#3A3D42', 'hitam'], ['cokelat', 'Cokelat', '#6B4A35', 'cokelat']], { lokal: 3, skate: 3 }, ['cotton'], { hand: 1 }),
  I('a_phone', 'held', 'HP Lipat Berlian', [['pink', 'Pink', '#F7A9C4', 'pink'], ['perak', 'Perak', '#C9D3DE', 'perak'], ['putih', 'Putih', '#FFFFFF', 'putih']], { gyaru: 3, mcbling: 3, decora: 2, lokal: 2 }, ['shiny'], { hand: 1, gadget: 1 }),
  I('a_player', 'held', 'Pemutar Permen', [['hijau', 'Hijau', '#8DE04A', 'hijau'], ['oranye', 'Oranye', '#FF8A3D', 'oranye'], ['biru', 'Biru', '#59C8FF', 'biru']], { aero: 3, cyber: 2, lokal: 2 }, ['shiny'], { hand: 1, gadget: 1 }),
  I('a_beads', 'neck', 'Kalung Manik', [['pelangi', 'Pelangi', '#FFD23F', 'kuning'], ['biru', 'Biru', '#59C8FF', 'biru']], { decora: 3, aero: 1, lokal: 1 }, ['shiny']),
  I('a_choker', 'neck', 'Choker Kupu-Kupu', [['perak', 'Perak', '#C0C7D1', 'perak'], ['emas', 'Emas', '#E3C27A', 'emas']], { popstar: 3, mcbling: 3, cyber: 1 }, ['metal', 'shiny']),
  I('a_scarf', 'neck', 'Syal Rumbai', [['hitam', 'Hitam putih', '#111111', 'hitam'], ['merah', 'Merah', '#8E1530', 'merah']], { lokal: 3, skate: 2 }, ['cotton']),
  I('a_belt', 'belt', 'Sabuk Paku', [['hitam', 'Hitam', '#111111', 'hitam'], ['putih', 'Putih', '#F4F4F4', 'putih'], ['pink', 'Pink', '#FF3B7F', 'pink']], { skate: 3, popstar: 1, decora: 1 }, ['metal']),
  I('a_shield', 'face', 'Kacamata Visor', [['biru', 'Biru', '#38BDF8', 'biru'], ['oranye', 'Oranye', '#FF7A3D', 'oranye'], ['cermin', 'Cermin', '#C9D3DE', 'perak']], { cyber: 3, popstar: 3 }, ['shiny', 'clear']),
  I('a_tint', 'face', 'Kacamata Tanpa Bingkai', [['pink', 'Pink', '#F7A9C4', 'pink'], ['biru', 'Biru', '#8FD3FF', 'biru']], { mcbling: 3, popstar: 2, aero: 1 }, ['clear']),
  I('a_cap', 'hat', 'Topi Ratu Angkot', [['pink', 'Pink', '#FF5FA2', 'pink'], ['biru', 'Biru', '#2D4A7A', 'biru']], { lokal: 3, mcbling: 3, skate: 2 }, []),
  I('a_clips', 'hat', 'Jepit Ramai', [['pelangi', 'Pelangi', '#FFD23F', 'kuning'], ['pastel', 'Pastel', '#F7C6D4', 'pink']], { decora: 3, gyaru: 1 }, ['shiny']),
  I('a_band', 'hat', 'Bando Kain Lebar', [['putih', 'Putih', '#F4F4F4', 'putih'], ['tosca', 'Tosca', '#35B5C9', 'biru'], ['polka', 'Polkadot', '#D5404D', 'merah']], { aero: 3, lokal: 2 }, ['cotton']),
];
const HAIRCOL = [['hitam', 'Hitam', '#17120F', 'hitam'], ['cokelat', 'Cokelat highlight', '#6A3A22', 'cokelat'], ['madu', 'Madu', '#C08A4A', 'cokelat'], ['merah', 'Merah', '#8E1A28', 'merah'], ['pirang', 'Pirang pink', '#EBCFA0', 'pink'], ['biru', 'Hitam biru', '#2FA8E0', 'biru']];
ITEMS.push(
  I('h_lurus', 'hair', 'Lurus Highlight', HAIRCOL, { mcbling: 3, popstar: 3, lokal: 1 }),
  I('h_rebond', 'hair', 'Rebonding', [['hitam', 'Hitam', '#17120F', 'hitam'], ['cokelat', 'Cokelat', '#4A2A1E', 'cokelat'], ['madu', 'Madu', '#C08A4A', 'cokelat'], ['merah', 'Merah', '#8E1A28', 'merah'], ['pirang', 'Pirang', '#EBCFA0', 'kuning'], ['biru', 'Biru', '#1F6E9C', 'biru']], { lokal: 3, aero: 2, cyber: 1 }),
  I('h_kuncir', 'hair', 'Kuncir Dua Zigzag', HAIRCOL, { decora: 3, skate: 2, aero: 1 }),
  I('h_cepol', 'hair', 'Cepol Dua', HAIRCOL, { cyber: 3, decora: 3, skate: 1 }),
  I('h_bob', 'hair', 'Bob Jentik', HAIRCOL, { aero: 3, skate: 3, lokal: 2 }),
  I('h_ikal', 'hair', 'Ikal Gyaru', HAIRCOL, { gyaru: 3, popstar: 2, mcbling: 2 }),
);
const ITEM = Object.fromEntries(ITEMS.map(i => [i.id, i]));

/* ---------- brief ---------- */
const MUST = {
  gadget:  { n: 'bawa gadget',             f: i => i.gadget },
  denim:   { n: 'ada bahan jins',          f: i => i.mat.includes('denim') },
  shiny:   { n: 'ada bahan mengilap',      f: i => i.mat.includes('shiny') && ['top', 'bottom', 'dress', 'outer', 'shoes'].includes(i.slot) },
  eye:     { n: 'pakai kacamata',          f: i => i.slot === 'face' },
  fluffy:  { n: 'ada yang empuk atau berbulu', f: i => i.mat.includes('fluffy') },
  bag:     { n: 'bawa tas',                f: i => i.slot === 'bag' },
  neckbelt:{ n: 'dasi, kalung, syal, atau sabuk', f: i => i.slot === 'neck' || i.slot === 'belt' || i.tie },
  chunky:  { n: 'sepatu sol tebal',        f: i => i.chunky },
  acc3:    { n: 'minimal 3 aksesori',      count: 3, f: i => ['bag', 'held', 'neck', 'belt', 'face', 'hat'].includes(i.slot) },
  legs:    { n: 'pakai kaus kaki atau leg warmer', f: i => i.slot === 'socks' },
  skirty:  { n: 'rok atau dress',          f: i => i.slot === 'dress' || i.leg === 'skirt' },
  hat:     { n: 'ada sesuatu di kepala',   f: i => i.slot === 'hat' },
  boot:    { n: 'pakai bot',               f: i => i.boot },
  clear:   { n: 'ada yang bening',         f: i => i.mat.includes('clear') },
  outer:   { n: 'pakai luaran',            f: i => i.slot === 'outer' },
};
const BRIEFS = [
  { id: 'counter', from: 'Yanti', nick: 'yanti_counterpulsa', icon: 'amor', title: 'Jaga Counter', wall: 'rumput',
    msg: ['Raaa, gw jaga counter pulsa sendirian sampe magrib.', 'Temenin dong. Santai aja, yang penting anak sini banget.', 'Bawa HP atau apa kek, biar kayak pegawai.'],
    main: 'lokal', side: 'mcbling', color: ['denim', 'biru'], colorN: 'biru atau biru jins', must: ['gadget', 'denim'],
    win: 'Pelanggan ngira lo yang punya counter!', ok: 'Lumayan. Yang beli voucher jadi lama milihnya.', bad: 'Hmm, lo salah kostum ya? Ini counter, Ra.' },
  { id: 'clip', from: 'Dimas', nick: 'dimas_vj', icon: 'kuickshow', title: 'Video Clip Sore Ini', wall: 'kota',
    msg: ['Ra, model video clip gw kabur ke Bandung.', 'Syutingnya jam 4. Lo gantiin ya? Panggungnya serba krom.', 'Kacamatanya jangan lupa. Lampunya silau parah.'],
    main: 'popstar', side: 'cyber', color: ['perak', 'putih'], colorN: 'perak atau putih', must: ['shiny', 'eye'],
    win: 'Sutradara minta lo jadi pemeran utama. Serius.', ok: 'Oke, masuk gambar. Di belakang dikit ya.', bad: 'Kita blur dulu deh bajunya.' },
  { id: 'mall', from: 'Tasya', nick: 'tasya_xoxo', icon: 'package_favorite', title: 'AC Mall Kedinginan', wall: 'salju',
    msg: ['Jadi kan ke mall? AC-nya kayak kutub tau.', 'Pake yang anget tapi tetep mahal keliatannya.', 'Pink pink pink. Tas kecil wajib.'],
    main: 'mcbling', side: 'gyaru', color: ['pink'], colorN: 'pink', must: ['fluffy', 'bag'],
    win: 'Mbak-mbak butik nyapa lo duluan. Biasanya gw dicuekin.', ok: 'Cakep, tapi gw masih kedinginan liatnya.', bad: 'Kita ke basement aja yuk. Sepi.' },
  { id: 'band', from: 'Bagas', nick: 'bagas_drum', icon: 'kopete', title: 'Bassis Dadakan', wall: 'kota',
    msg: ['Bassis kita diare. Pensi mulai dua jam lagi.', 'Lo tinggal berdiri, tampang galak, pegang bass.', 'Item-item gitu. Sepatunya yang bisa nendang ampli.'],
    main: 'skate', side: 'lokal', color: ['hitam'], colorN: 'hitam', must: ['neckbelt', 'chunky'],
    win: 'Penonton teriakin nama lo. Nama band kita ga ada yang tau.', ok: 'Boleh. Dari jauh keliatan garang.', bad: 'Penonton ngira lo panitia konsumsi.' },
  { id: 'clips', from: 'Ayu', nick: 'ayu_harajuku', icon: 'kcoloredit', title: 'Jepit Lebih Banyak dari Rambut', wall: 'kosmos',
    msg: ['RARAAA komunitas gw kumpul di taman jam 3!!', 'Aturannya cuma satu: kalo keliatan kebanyakan, tambahin.', 'Kakinya juga harus rame ya!!'],
    main: 'decora', side: 'gyaru', color: ['kuning', 'pink'], colorN: 'kuning atau pink', must: ['acc3', 'legs'],
    win: 'Lo difoto 14 orang dan satu burung merpati!!', ok: 'Lucu!! Tapi masih bisa ditambahin lagi!!', bad: 'Kok sepi... lo sakit?' },
  { id: 'picnic', from: 'Pak Heru', nick: 'heru_wallpaper', icon: 'kweather', title: 'Piknik di Wallpaper', wall: 'bukit',
    msg: ['Selamat siang Mbak Rara. Saya yang bikin wallpaper kantor.', 'Kami perlu model untuk foto bukit hijau. Mohon tampil segar.', 'Rok atau dress ya Mbak, biar kena angin.'],
    main: 'aero', side: 'lokal', color: ['hijau', 'biru'], colorN: 'hijau atau biru', must: ['skirty', 'hat'], me: 'baik pak, saya pilih baju dulu ya',
    win: 'Terima kasih Mbak. Ini akan terpasang di 4.000 komputer kantor.', ok: 'Bagus Mbak. Nanti saya tambah gelembung.', bad: 'Mungkin kami pakai foto pohonnya saja, Mbak.' },
  { id: 'shibuya', from: 'Mei', nick: 'mei_shibuya', icon: 'colors', title: 'Janjian di Penyeberangan', wall: 'pelangi',
    msg: ['Aku udah di Tokyo! Kamu mendarat jam berapa?', 'Temen-temenku pada gyaru semua. Kamu ikutan ya.', 'Rambut gede, kaus kaki melorot, luaran jangan ketinggalan.'],
    main: 'gyaru', side: 'mcbling', color: ['putih', 'pink'], colorN: 'putih atau pink', must: ['legs', 'outer'], me: 'bentar ya, aku buka lemari dulu',
    win: 'Kamu difoto buat majalah street fashion. Masuk cover!', ok: 'Kawaii! Tapi masih kurang heboh dikit.', bad: 'Kamu kayak turis yang nyari stasiun.' },
  { id: 'newyear', from: 'Robi', nick: 'robi_warnet', icon: 'konquest', title: 'Pesta Milenium Telat', wall: 'laut',
    msg: ['Warnet gw bikin pesta milenium. Iya, telat lima tahun.', 'Temanya masa depan versi tahun 1999.', 'Wajib ada yang bening. Bot juga. Komputer gw aman kok.'],
    main: 'cyber', side: 'popstar', color: ['perak', 'biru'], colorN: 'perak atau biru', must: ['clear', 'boot'],
    win: 'Lampu warnet mati, tapi lo tetep nyala.', ok: 'Udah kayak dari tahun 2010. Jauh banget itu.', bad: 'Itu baju tahun sekarang, Ra.' },
];

/* ---------- kombo rahasia ---------- */
const has = (w, id) => Object.values(w).some(x => x && x.id === id);
const worn = w => Object.values(w).filter(Boolean).map(x => ({ ...ITEM[x.id], fam: ITEM[x.id].v.find(v => v.k === x.v)?.f, vk: x.v }));
const COMBOS = [
  { id: 'dresspants', n: 'Dress di Atas Celana', hint: 'Dress dipakai, celananya jangan dilepas. Tahun 2004 bilang boleh.', f: w => w.dress && w.bottom && ['wide', 'slim'].includes(ITEM[w.bottom.id].leg) },
  { id: 'velour', n: 'Setelan Beludru', hint: 'Atas bawah, bahan sama, warna sama.', f: w => w.outer?.id === 'o_velour' && w.bottom?.id === 'b_velour' && w.outer.v === w.bottom.v },
  { id: 'denim', n: 'Jins Ketemu Jins', hint: 'Karpet merah, tahun 2001.', f: w => w.outer?.id === 'o_denim' && w.bottom && ITEM[w.bottom.id].mat.includes('denim') },
  { id: 'chrome', n: 'Sendok Sayur', hint: 'Empat barang perak sekaligus.', f: w => worn(w).filter(i => i.fam === 'perak').length >= 4 },
  { id: 'mono', n: 'Satu Warna Kaku', hint: 'Lima barang pink. Tidak kurang.', f: w => worn(w).filter(i => i.fam === 'pink' && i.slot !== 'hair').length >= 5 },
  { id: 'angkot', n: 'Ratu Angkot', hint: 'Topi, tas selempang, dan sneaker tebal.', f: w => has(w, 'a_cap') && has(w, 'a_msgr') && has(w, 's_sneak') },
  { id: 'clear', n: 'Tembus Pandang', hint: 'Tiga barang bening.', f: w => worn(w).filter(i => i.mat.includes('clear')).length >= 3 },
  { id: 'full', n: 'Semua Dipakai', hint: 'Isi semua tempat yang bisa diisi.', f: w => ['outer', 'shoes', 'socks', 'neck', 'belt', 'face', 'hat', 'hair'].every(s => w[s]) && (w.bag || w.held) && (w.dress || (w.top && w.bottom)) },
];

const MAKEUP = {
  skin: { n: 'Kulit', o: [['terang', 'Terang', '#F1C6A8'], ['sawo', 'Sawo matang', '#E0A47C'], ['tan', 'Cokelat', '#B9774F'], ['gelap', 'Cokelat tua', '#7A4A32']] },
  iris: { n: 'Mata', o: [['cokelat', 'Cokelat', '#8A4A1C'], ['madu', 'Madu', '#C98A2B'], ['hijau', 'Hijau', '#5C9B4A'], ['biru', 'Biru', '#3E8FD0'], ['abu', 'Abu', '#8A95A3']] },
  lid:  { n: 'Eyeshadow', o: [['polos', 'Polos', '#E9C3AC'], ['biru', 'Biru es', '#A9D8F5'], ['pink', 'Pink', '#F58DBB'], ['emas', 'Perunggu', '#B9803C'], ['smoky', 'Smoky', '#3A3A40'], ['aqua', 'Aqua', '#3CC3CC'], ['perak', 'Perak', '#C6CED8'], ['hijau', 'Lime', '#A5DB45']] },
  lip:  { n: 'Lipstik', o: [['pink', 'Pink', '#E0559A'], ['nude', 'Nude', '#D29A86'], ['frost', 'Frost', '#E9BFD3'], ['cokelat', 'Cokelat', '#8A4632'], ['merah', 'Merah', '#C3172E'], ['plum', 'Plum', '#6B2450']] },
  brow: { n: 'Alis', o: [['hitam', 'Hitam', '#1E1512'], ['cokelat', 'Cokelat', '#4A2A1C'], ['pirang', 'Pirang', '#A5794A'], ['merah', 'Merah', '#6E1F1E']] },
};
const EXPR = { open: 'Biasa', look: 'Lirik', cool: 'Jutek', happy: 'Senang', wink: 'Kedip' };
const WALLS = [
  ['rumput', '337', 'Rumput & Gelembung'], ['bukit', '202', 'Bukit Pagi'], ['kosmos', '130', 'Kosmos Senja'], ['laut', '324', 'Kota Bawah Laut'],
  ['kota', '131', 'Kota Grid'], ['dermaga', '359', 'Dermaga'], ['salju', '335', 'Kota Salju'], ['pelangi', '106', 'Pelangi'], ['jemuran', '192', 'Jemuran Foto'],
];
if (typeof module !== 'undefined') module.exports = { STYLES, FAMILIES, NEUTRAL, CATS, ITEMS, ITEM, BRIEFS, MUST, COMBOS, MAKEUP, WALLS, SLOT_NAME };
