# dandan!

Game dandan-dandanan di browser. Bentuknya meniru program komputer rumah tahun 2005: alat krom dengan layar LCD yang memutar lemari baju, di atas desktop bergaya Frutiger Aero.

Yang didandani adalah Rara, 24 tahun, penyiar radio.

![Rara di layar utama dengan jaket jins, celana kargo, dan topi trucker](docs/layar-utama.jpg)

## Main

Tidak perlu instalasi atau proses build. Jalankan server statis dari folder ini:

```sh
python -m http.server 8000
```

Lalu buka <http://localhost:8000>.

Isi game:

- 57 barang dalam 10 kategori, plus riasan, ekspresi, dan warna kulit
- 8 pesan teman yang memberi nilai 1 sampai 4 bintang
- 8 kombo rahasia
- Foto stiker dengan latar, pose, stiker, bingkai, dan tulisan, tersimpan sebagai PNG 720×960
- 9 wallpaper

![Jendela Foto Stiker](docs/foto-stiker.jpg)

| Tombol | Fungsi |
| --- | --- |
| `1` sampai `0` | pilih kategori |
| `Q` dan `E` | kategori sebelum dan sesudah |
| panah | pindah di dalam rak |
| `P` | foto stiker |

Daftar lengkap ada di menu dalam game.

## Isi folder

| Folder | Isi |
| --- | --- |
| `js/` | kode game, JavaScript biasa tanpa pustaka |
| `css/`, `fonts/`, `img/`, `audio/` | tampilan dan aset siap pakai |
| `art/` | skrip Blender dan Python yang membuat boneka, baju, dan bodi alat |
| `tests/` | uji asap dengan Playwright |
| `licenses/` | teks lisensi aset pihak ketiga |

`js/assets.js` dibuat oleh `art/build.py`. Jangan sunting dengan tangan.

## Uji

```sh
pip install playwright
playwright install chromium
python tests/smoke.py
```

Uji ini hanya berjalan di Chromium.

## Lisensi

Kode game, skrip di `art/`, dan gambar buatan sendiri memakai [lisensi MIT](LICENSE).

Lisensi MIT itu tidak berlaku untuk wallpaper, ikon, stiker, suara, musik, huruf, dan model dasar tubuh. Semua itu milik pihak lain dan tetap memakai lisensi aslinya. Sumbernya ada di [CREDITS.md](CREDITS.md).
