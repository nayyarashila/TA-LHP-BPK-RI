# Analisis pola kelemahan tata kelola TI pada LHP BPK RI (topic modeling)

Tugas Akhir Nayyara Ashila (S-1 Teknologi Informasi, ITS). Repositori ini memuat kode dan data olahan penelitian. PDF LHP tidak disertakan; dokumen sumber dapat diperoleh dari laman resmi BPK RI atau melalui PPID.

## Isi folder
- `config.py`, `requirements.txt` — jalur berkas, parameter penelitian, dan daftar pustaka beserta versinya.
- `src/` — skrip pra-pemrosesan, pemodelan, evaluasi, interpretasi, dan pemeriksaan validasi (daftarnya di bawah). Kamus normalisasi, daftar stopword, dan sumber daya lain ada di `src/resources/`.
- `data/interim/` — `temuan.csv` (butir temuan hasil ekstraksi) dan `keandalan/` (perbandingan label untuk uji keandalan).
- `data/processed/` — `label_final.csv`, `isi_model.csv`, `korpus_A.csv`, `korpus_AB.csv`, korpus sensitivitas (`korpus_*_sens_*.csv`), dan `teks/` (`teks_embedding`, `teks_bow`).
- `outputs/tables/` — tabel hasil pemodelan, perbandingan, sensitivitas, bahan interpretasi topik, sampel validasi peneliti, dan laporan keandalan.

## Skrip
Skrip dijalankan dari folder utama dengan Python 3.10+ dan paket pada `requirements.txt`.

Alur pemodelan, sesuai urutan:

1. `python src/preprocess.py` — membentuk `data/processed/teks/` dari korpus A dan AB.
2. `python src/model_bertopic.py --korpus A` — grid BERTopic korpus A.
3. `python src/model_bertopic.py --korpus A --hanya-tabel31`
4. `python src/model_bertopic.py --korpus AB --hanya-tabel31`
5. `python src/model_baseline.py` — pembanding LDA dan NMF.
6. `python src/sensitivitas.py` — uji sensitivitas konfigurasi terpilih.
7. `python src/evaluate.py` — `ringkasan_pemodelan.md` dan saran konfigurasi.

Embedding dan penetapan topik disimpan di `outputs/models/`, yang tidak disertakan. Karena itu langkah 6 dan 7, serta `bahan_interpretasi.py`, baru bisa dijalankan sesudah langkah 2.

Skrip lain:

- `bahan_interpretasi.py` — bahan interpretasi topik; berkas xlsx yang sudah ada tidak ditimpa.
- `sampel_baca_topik.py` — cuplikan butir per topik untuk dibaca.
- `cobit_summary.py` — rekap pemetaan COBIT 2019 dari isian peneliti.
- `isi_model.py` — `data/processed/isi_model.csv` dari `temuan.csv`, dengan pemeriksaan kutipan label.
- `kappa_peneliti.py` — kesepakatan peneliti dan label otomatis pada sampel validasi.
- `keterbatasan_sampel.py` — sebaran panjang butir sebagai keterbatasan sampel validasi.
- `metrik.py`, `kesepakatan.py`, `kutipan.py`, `laporan_pilihan.py` — modul yang dipakai skrip lain.

## Arti akhiran `_tabel31`
Berkas `bertopic_run_*_tabel31.csv` dan `bertopic_konfigurasi_*_tabel31.csv` berisi hasil konfigurasi acuan di Tabel 3.1 proposal saja (`n_neighbors`=15, `n_components`=5, `min_dist`=0.0, `min_cluster_size`=10), untuk opsi1 dan opsi4 dengan seed 42–46. Berkas tanpa akhiran itu (`bertopic_run_A.csv`, `bertopic_konfigurasi_A.csv`) berisi grid penuh `n_neighbors` x `min_cluster_size`.

## Catatan
- Repositori ini tidak memuat kode ekstraksi PDF, pelabelan, dan pembentukan korpus. `temuan.csv`, `label_final.csv`, dan `korpus_*.csv` disertakan sebagai data olahan. Sebagian laporan di `outputs/tables/` dibuat oleh skrip yang tidak disertakan.
- Seed 42 dipakai pada semua komponen stokastik, kecuali pada uji stabilitas antar-seed.
- Hasil model adalah bahan interpretasi eksploratif. Pemetaan topik ke domain COBIT 2019 dilakukan manual oleh peneliti dan bukan pengukuran kapabilitas atau kepatuhan.
