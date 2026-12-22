# Sumber gambar

Skrip di sini membuat boneka, 57 barang, dan bodi alat. Hasil akhirnya sudah ada di `img/`, jadi folder ini tidak dibutuhkan untuk bermain.

Ini arsip kerja, bukan alat yang rapi. Hanya `bl/face.py`, `bl/mk_doll.py`, `bl/base.py`, dan mode uji `g/b_mini.py` yang sudah dicoba ulang dari folder ini.

| Berkas | Isi |
| --- | --- |
| `bl/` | tubuh, wajah, rambut, sepatu, dan peralatan simulasi kain |
| `g/<id>.py` | satu skrip per barang, dengan id yang sama seperti di `js/data.js` |
| `g/art/` | gambar cetak dan tekstur kain buatan sendiri |
| `skin/` | bodi alat krom |
| `build.py` | menggabungkan hasil render menjadi WebP dan `js/assets.js` |

## Cara pakai

Perlu Blender 5.2, Node.js, serta Python dengan `numpy`, `pillow`, dan `playwright`. Semua perintah dijalankan dari folder `art/`.

1. Unduh [Universal Base Characters](https://quaternius.itch.io/universal-base-characters) (CC0), lalu ekstrak ke `research/quaternius/`.
2. Buat tekstur wajah: `mkdir -p face view && python bl/face.py`
3. Buat boneka, lalu beri baju dasarnya: `./run.sh bl/mk_doll.py`, kemudian `./run.sh bl/base.py`. Bila Blender kehabisan memori, jalankan `./run.sh bl/fixdoll.py` dan pakai `bl/doll.new.blend` sebagai `bl/doll.blend`.
4. Render satu barang: `./run.sh g/b_mini.py` untuk uji cepat, atau tambahkan `-- final` untuk hasil akhir di `out/`.
5. Setelah hasil akhir semua barang ada di `out/`, jalankan `python build.py`. Skrip ini menimpa `js/assets.js`, dan barang yang belum dirender akan hilang dari game.

Atur `BLENDER` bila program Blender tidak ada di `PATH`.
