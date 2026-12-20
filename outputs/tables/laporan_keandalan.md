# Laporan keandalan pelabelan kelayakan

Versi aturan: v6_triase.

Cek kutipan serta uji (a) dan (b) hanya mengukur konsistensi internal pelabel otomatis yang sama. Ketiganya bukan validasi manusia. Perbandingan dengan penilaian peneliti ada di bagian 5.

## 1. Kelengkapan dan verifikasi kutipan (seluruh N)
- Berlabel terverifikasi: 1024/1024; kunci ganda: 0
- Putaran pelabelan: 158 (selesai=94, limit=64)
- kutipan_pokok: OK=1023, OK_SPASI=1
- kutipan_kondisi: OK=620, -=404
- kutipan_sebab_akibat: OK=620, -=404
- sumber_label: baca_penuh=620, triase_otomatis=404
- Arti status: OK = kutipan ada di isi butir itu. OK_SPASI = cocok bila spasi diabaikan (kata menempel karena ekstraksi). "-" = tidak diwajibkan atau tidak ada.
- Cek ini hanya membuktikan bahwa kutipan ada di butir. Benar tidaknya penilaian tidak diperiksa.

## 2. Audit pembacaan dan akses (dari log proses)
- Butir yang seluruh barisnya dibaca: 1022/1024. Sisanya 2 butir, cakupan minimum 99.7%.
- Ini hanya menunjukkan teks terbaca seluruhnya, bukan bahwa setiap bagian dipahami.
- Menulis atau mengubah file di luar area kerja putaran itu: 0.
- Putaran yang membuka hasil label dokumen lain: 1 (putaran 039).
- Perintah shell yang sempat berjalan: 3 (daftar isi folder).

## 3. (a) Uji acak butir yang dilewati triase
- Populasi `triase_otomatis`: 404 butir. Sampel acak 30 butir (seed 42) dilabeli penuh dalam putaran baru yang tidak mengetahui status triasenya.
- Kategori hasil baca penuh: tidak=30
- relevan_TI hasil baca penuh: tidak=27, mungkin=3

| definisi "terlewat" | di sampel | persen (CI 95% Wilson) | perkiraan di populasi triase (CI) |
|---|---|---|---|
| ada_unsur_TI (kategori bukan tidak) | 0/30 | 0.0% (0.0–11.4) | 0 (0–46) |
| layak_korpus_A (kuat/borderline_bisa_dipakai) | 0/30 | 0.0% (0.0–11.4) | 0 (0–46) |
| layak_korpus_AB | 0/30 | 0.0% (0.0–11.4) | 0 (0–46) |

- Uji ini tidak mengubah label utama. Sampelnya hanya 30, jadi interval kepercayaannya lebar.

## 4. (b) Uji ulang buta
- Sampel acak 30 butir dari seluruh N (seed 42). sumber_label pada pelabelan pertama: baca_penuh=18, triase_otomatis=12.

| ukuran | sepakat | persen (CI 95%) | kappa (CI 95%) |
|---|---|---|---|
| kategori_kelayakan (4 kelas) | 26/30 | 86.7% (73.333–96.667) | 0.779 (0.555–0.945) |
| kategori_kelayakan (kappa berbobot linear, ordinal) | 26/30 | 86.7% (73.333–96.667) | 0.859 (0.692–0.966) |
| masuk korpus_A (ya/tidak) | 29/30 | 96.7% (90.0–100.0) | 0.889 (0.595–1.0) |
| masuk korpus_AB (ya/tidak) | 30/30 | 100.0% (100.0–100.0) | 1.0 (1.0–1.0) |
| kategori tidak vs bukan tidak | 28/30 | 93.3% (83.333–100.0) | 0.865 (0.645–1.0) |
| relevan_TI (3 kelas) | 30/30 | 100.0% (100.0–100.0) | 1.0 (1.0–1.0) |
| kategori_kelayakan, hanya butir yang pertama kali dibaca penuh | 14/18 | 77.8% (55.556–94.444) | 0.688 (0.4–0.92) |

Matriks kategori_kelayakan (baris = pelabelan pertama, kolom = ulang):

| pertama \ ulang | tidak | borderline_lemah | borderline_bisa_dipakai | kuat |
|---|---|---|---|---|
| tidak | 16 | 0 | 0 | 0 |
| borderline_lemah | 2 | 6 | 1 | 0 |
| borderline_bisa_dipakai | 0 | 0 | 2 | 1 |
| kuat | 0 | 0 | 0 | 2 |

- Selisih lebih dari satu tingkat: 0 butir.
- Uji (a) dan (b): 7 putaran (selesai=7), 18.8 menit.
- Pengujian buta: pelabelan ulang dijalankan di direktori sementara tanpa label. Log proses tidak mencatat akses ke luar direktori itu yang berhasil.
- Cakupan baca pada uji: 60/60 butir dibaca seluruh barisnya (minimum 100.0%).
- Beda dari pelabelan pertama: satu putaran berisi butir dari beberapa dokumen (tanpa konteks satu dokumen), PDF tidak disediakan, dan akses shell dimatikan.

## 5. (c) Validasi peneliti
- Berkas: `outputs/tables/sampel_validasi_peneliti.xlsx`. Teks butir: `outputs/tables/validasi_teks/`.
- Isi: 20 butir dari korpus kerja (periode dokumen beririsan 2022-2025, bukan LK, tanpa butir dokumen ke-039), seed 42.
- Susunan: 5 butir per kategori label otomatis. Di tiap kategori, 4 butir isinya <= 15.000 karakter dan 1 butir 15.001-30.000 karakter.
- Kunci label otomatis: `data/interim/keandalan/kunci_validasi_20.csv`.
- Sampel lama (30 butir) tidak diisi. Arsipnya di `outputs/tables/arsip/`.
- Keterbatasan: butir > 30.000 karakter tidak terwakili (lihat `outputs/tables/keterbatasan_sampel_validasi.md`). Jumlah per kategori dibuat seimbang, jadi angka berlaku untuk sampel ini, bukan perkiraan populasi.

Hasil (dihitung 2026-12-01T22:02:14, n = 20):

| ukuran | sepakat | persen (CI 95%) | kappa (CI 95%) |
|---|---|---|---|
| kategori_kelayakan (4 kelas) | 11/20 | 55.0% (35.0–75.0) | 0.4 (0.122–0.648) |
| masuk korpus_A (ya/tidak) | 16/20 | 80.0% (60.0–95.0) | 0.6 (0.2–0.9) |

Matriks konfusi (baris = peneliti, kolom = label otomatis). Dalam kurung: CI 95% bootstrap per sel.

| peneliti \ otomatis | kuat | borderline_bisa_dipakai | borderline_lemah | tidak |
|---|---|---|---|---|
| kuat | 4 [1-8] | 1 [0-3] | 0 [0-0] | 0 [0-0] |
| borderline_bisa_dipakai | 1 [0-3] | 1 [0-3] | 1 [0-3] | 0 [0-0] |
| borderline_lemah | 0 [0-0] | 2 [0-5] | 1 [0-3] | 0 [0-0] |
| tidak | 0 [0-0] | 1 [0-3] | 3 [0-7] | 5 [2-9] |

- Jumlah per kelas (peneliti / otomatis): kuat 5/5, borderline_bisa_dipakai 3/5, borderline_lemah 3/5, tidak 9/5.
- Skrip membaca `label_peneliti` apa adanya. Label peneliti dan label otomatis tidak diubah.

Independensi: 7 butir (B02, B03, B09, B10, B16, B19, B20) tidak sepenuhnya independen. Hasil utama di atas tetap memakai 20 butir, termasuk 7 butir itu.

### Analisis tambahan: 13 butir yang independen

Kode: B01, B04, B05, B06, B07, B08, B11, B12, B13, B14, B15, B17, B18. Analisis ini tidak menggantikan hasil utama. Jumlah per kategori label otomatis di subset ini tidak lagi seimbang.

| ukuran | sepakat | persen (CI 95%) | kappa (CI 95%) |
|---|---|---|---|
| kategori_kelayakan (4 kelas) | 8/13 | 61.5% (30.769–84.615) | 0.449 (0.1–0.743) |
| masuk korpus_A (ya/tidak) | 11/13 | 84.6% (61.538–100.0) | 0.69 (0.217–1.0) |

Matriks konfusi subset (baris = peneliti, kolom = label otomatis):

| peneliti \ otomatis | kuat | borderline_bisa_dipakai | borderline_lemah | tidak |
|---|---|---|---|---|
| kuat | 4 | 1 | 0 | 0 |
| borderline_bisa_dipakai | 1 | 0 | 1 | 0 |
| borderline_lemah | 0 | 1 | 0 | 0 |
| tidak | 0 | 0 | 1 | 4 |

## 6. Tanda keraguan dari pelabelan
- keyakinan: tinggi=447, sedang=363, rendah=214
- Catatan label memuat KASUS_BARU: 37 butir; KASUS_BATAS: 505 butir.
- batas_ok = tidak: 132 butir di 55 dokumen. Catatan 116 butir di antaranya menyebut judul/pengantar subbab atau bagian lain yang menempel (dicari dengan kata kunci).

## 7. Lampiran (buka setelah validasi)
- `outputs/tables/lampiran_keandalan_BUKA_SETELAH_VALIDASI/`
