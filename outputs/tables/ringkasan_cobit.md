# Rekap pemetaan COBIT 2019 (angka agregat)

Dibuat oleh `src/cobit_summary.py` dari `bahan_interpretasi_isian.xlsx` (sheet `ringkasan`). Skrip hanya menghitung isian peneliti; label topik, kategori, dan pemetaan ke domain/proses COBIT ditulis oleh peneliti, bukan oleh model atau skrip.

## Apa yang dipetakan

- Unit pemetaan: **topik** hasil BERTopic SARAN-3 (korpus A, opsi4, n_neighbors=5, min_cluster_size=8), run seed 42. Bukan butir, bukan instansi, bukan seluruh LHP BPK RI.
- 8 topik memuat 163 butir; 25 butir outlier (topik -1) tidak dipetakan.
- Satu topik boleh dipetakan ke lebih dari satu domain. Topik multi-domain dihitung di setiap domainnya, jadi **jumlah butir per domain dihitung ganda dan kolom persen tidak menjumlah ke 100%**. Kolom `n_topik_domain_pertama` memberi hitungan tanpa ganda (hanya domain yang ditulis pertama, urutan penulisan tidak dinyatakan sebagai peringkat).
- Pemetaan ini bukan pengukuran capability atau maturity dan bukan penilaian kepatuhan terhadap COBIT 2019. Kode proses menunjukkan proses COBIT yang paling dekat dengan isi topik, bukan pelanggaran atas proses itu.
- Nama dan domain proses mengikuti ISACA, COBIT 2019 Framework: Introduction and Methodology (2018), Figure 5.1 (hlm. 33-35) dan subbab 4.2 (hlm. 20). Praktik per proses (dokumen Governance and Management Objectives) belum dipakai.

## 1. Distribusi per domain

| domain | nama | n_topik | id_topik | n_butir_dalam_topik_ganda | persen_dari_butir_terklaster | n_topik_domain_pertama | n_topik_fase |
|---|---|---|---|---|---|---|---|
| EDM | Evaluate, Direct and Monitor | 0 | - | 0 | 0.0 | 0 | 0 |
| APO | Align, Plan and Organize | 8 | 0; 1; 2; 3; 4; 5; 6; 7 | 163 | 100.0 | 7 | 8 |
| BAI | Build, Acquire and Implement | 6 | 1; 2; 3; 4; 6; 7 | 116 | 71.2 | 0 | 6 |
| DSS | Deliver, Service and Support | 6 | 0; 2; 3; 4; 5; 6 | 120 | 73.6 | 1 | 6 |
| MEA | Monitor, Evaluate and Assess | 2 | 1; 2 | 54 | 33.1 | 0 | 2 |

`n_topik` = topik yang mencantumkan domain itu di `domain_cobit`. `n_topik_fase` = topik yang mencantumkan domain itu lewat `fase_masalah`.

## 2. Proses yang dicantumkan

| kode | nama | n_topik_proses | id_topik_proses |
|---|---|---|---|
| APO01 | Managed I&T Management Framework | 4 | 1; 2; 3; 6 |
| APO02 | Managed Strategy | 1 | 6 |
| APO05 | Managed Portfolio | 1 | 1 |
| APO10 | Managed Vendors | 2 | 4; 7 |
| APO13 | Managed Security | 1 | 0 |
| APO14 | Managed Data | 3 | 2; 4; 5 |
| BAI02 | Managed Requirements Definition | 1 | 6 |
| BAI03 | Managed Solutions Identification and Build | 6 | 1; 2; 3; 4; 6; 7 |
| BAI05 | Managed Organizational Change | 2 | 1; 6 |
| BAI08 | Managed Knowledge | 1 | 1 |
| BAI11 | Managed Projects | 1 | 7 |
| DSS01 | Managed Operations | 2 | 0; 6 |
| DSS02 | Managed Service Requests and Incidents | 1 | 6 |
| DSS05 | Managed Security Services | 1 | 0 |
| DSS06 | Managed Business Process Controls | 4 | 2; 3; 4; 5 |
| MEA01 | Managed Performance and Conformance Monitoring | 2 | 1; 2 |

## 3. Pemetaan per topik

| id_topik | ukuran | label_topik | kategori | domain_cobit | proses_cobit | fase_masalah |
|---|---|---|---|---|---|---|
| 0 | 31 | Keamanan informasi dan pengendalian akses pada layanan berbasis TI | Campuran (tata kelola dan teknis) | DSS; APO | DSS05; DSS01; APO13 | Operasional (DSS); Perencanaan (APO) |
| 1 | 31 | Lemahnya manajemen serta pemantauan dan evaluasi penyelenggaraan SPBE/SIPD pada kementerian | Tata kelola TI | APO; BAI; MEA | APO01; APO05; BAI03; BAI05; BAI08; MEA01 | Perencanaan (APO); Pemantauan (MEA); Pembangunan/penerapan (BAI) |
| 2 | 23 | Digitalisasi pelayanan perizinan dan pemungutan pajak daerah, serta pengelolaan data dan infrastruktur pendukungnya | Campuran (tata kelola dan operasional) | APO; BAI; DSS; MEA | APO01; APO14; BAI03; DSS06; MEA01 | Perencanaan (APO); Pembangunan/penerapan (BAI); Operasional (DSS); Pemantauan (MEA) |
| 3 | 19 | Perencanaan, pengendalian, dan keandalan sistem informasi pada berbagai instansi pemerintah dan BUMN | Tata kelola TI | APO; BAI; DSS | APO01; BAI03; DSS06 | Operasional (DSS); Perencanaan (APO); Pembangunan/penerapan (BAI) |
| 4 | 18 | Verifikasi klaim, pemadanan data peserta, dan integrasi aplikasi pada layanan jaminan kesehatan | Campuran (sebagian bukan tata kelola TI) | APO; DSS; BAI | APO14; APO10; DSS06; BAI03 | Operasional (DSS); Perencanaan (APO); Pembangunan/penerapan (BAI) |
| 5 | 16 | Tata kelola data pendidikan: perencanaan, kualitas, dan pemanfaatan data (PDDikti, Dapodik) | Tata kelola TI (manajemen data) | APO; DSS | APO14; DSS06 | Operasional (DSS); Perencanaan (APO) |
| 6 | 13 | Perencanaan, pengelolaan, dan dukungan layanan SIMRS pada rumah sakit | Tata kelola TI | APO; BAI; DSS | APO01; APO02; BAI02; BAI03; BAI05; DSS01; DSS02 | Operasional (DSS); Perencanaan (APO); Pembangunan/penerapan (BAI) |
| 7 | 12 | Pengadaan dan pelaksanaan kontrak pengembangan sistem informasi (keterlambatan, kesesuaian ketentuan, nilai kontrak) | Pengadaan dan kontrak TI (kepatuhan) | APO; BAI | APO10; BAI03; BAI11 | Pembangunan/penerapan (BAI); Perencanaan (APO) |

## 4. Kategori x domain (jumlah topik)

| kategori | EDM | APO | BAI | DSS | MEA | n_topik |
|---|---|---|---|---|---|---|
| Campuran (tata kelola dan teknis) | 0 | 1 | 0 | 1 | 0 | 1 |
| Tata kelola TI | 0 | 3 | 3 | 2 | 1 | 3 |
| Campuran (tata kelola dan operasional) | 0 | 1 | 1 | 1 | 1 | 1 |
| Campuran (sebagian bukan tata kelola TI) | 0 | 1 | 1 | 1 | 0 | 1 |
| Tata kelola TI (manajemen data) | 0 | 1 | 0 | 1 | 0 | 1 |
| Pengadaan dan kontrak TI (kepatuhan) | 0 | 1 | 1 | 0 | 0 | 1 |

Kategori ditulis peneliti sebagai teks bebas, jadi tiap nilai berbeda dihitung sebagai satu kelompok.

## 5. Konsistensi fase masalah dan domain

Fase masalah (Perencanaan = APO, Pembangunan/penerapan = BAI, Operasional = DSS, Pemantauan = MEA, Pengarahan = EDM) dibaca peneliti dari butir-butir topik. Tabel berikut memuat topik yang domain turunan fasenya berbeda dari `domain_cobit`; perbedaan itu perlu diselaraskan atau dijelaskan di kolom `catatan`.

Semua topik: domain dari `fase_masalah` sama dengan `domain_cobit`.

## Batas interpretasi

- Hasil menggambarkan satu run (seed 42) pada korpus A (188 butir). Pada seed lain, jumlah dan isi topik bisa berubah (lihat `ringkasan_pemodelan.md`, ARI antar-seed SARAN-3 median 0,746).
- Beberapa topik dibentuk oleh objek (mis. nama instansi atau jenis layanan), bukan oleh jenis kelemahan; alasan pemetaan, fase, dan batasnya per topik ada di kolom `catatan` file isian.
- Satu pemeta; belum ada pemeta kedua dan belum ada uji kesepakatan, jadi pemetaan ini tidak boleh disebut tervalidasi.
- Distribusi di atas tidak boleh dibaca sebagai peringkat kelemahan tata kelola per domain.

Grafik: `outputs/figures/cobit_domain.png`, `outputs/figures/cobit_matriks.png`.
