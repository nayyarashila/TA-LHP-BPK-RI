# Ringkasan pemodelan (angka agregat)

Dibuat oleh `src/evaluate.py`. Isinya hanya angka, tanpa kata topik, teks, atau label butir. Topik hasil model bukan kategori kelemahan tata kelola. Satu metrik saja tidak dipakai untuk menyatakan satu model lebih unggul.

Label kelayakan korpus sudah divalidasi peneliti pada sampel 20 butir (7 di antaranya tidak sepenuhnya independen): kappa 4 kelas 0.40, kappa biner masuk korpus_A 0.60 (`laporan_keandalan.md` bagian 5). Label korpus tidak diubah sesudahnya.

Angka BERTopic dan LDA per konfigurasi adalah median 5 seed (42, 43, 44, 45, 46). NMF (nndsvd) dijalankan sekali (seed 42).

Arti kolom:

- *terbesar*: proporsi dokumen di topik terbesar.
- *topik dominan 1 LHP*: topik yang > 50% dokumennya dari satu LHP.
- *topik layak*: ukuran >= 5 dan tidak dominan 1 LHP.
- *ARI*: dihitung antar semua pasangan seed; outlier dianggap satu kelompok.
- *ARI terklaster*: hanya dokumen yang terklaster di kedua seed.
- *Jaccard*: kecocokan terbaik tiap topik dengan topik di seed lain.

## 1. Data masukan

| korpus | opsi | butir | LHP | kata (median) | token BoW (median) | unigram | bigram |
|---|---|---|---|---|---|---|---|
| A | opsi1 | 188 | 52 | 150 | 69 | 573 | 397 |
| A | opsi4 | 188 | 52 | 351 | 159 | 1013 | 936 |
| AB | opsi1 | 248 | 63 | 150 | 69 | 689 | 525 |
| AB | opsi4 | 248 | 63 | 353 | 163 | 1225 | 1304 |

## 2. Embedding: pemotongan 128 token

- Model: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`; max_seq_length 128 token.
- opsi1: median 233 token (maks 387); 100% butir terpotong.
- opsi4: median 533 token (maks 855); 100% butir terpotong.
- Embedding opsi1 dan opsi4 identik pada 167/188 butir (toleransi 1e-6); cosine median 1.0000, minimum 0.9937.
- ARI hasil klaster opsi1 vs opsi4, konfigurasi dan seed sama (125 pasangan): median 0.594, minimum 0.019, maksimum 0.973.
- Karena itu, opsi1 vs opsi4 pada BERTopic bukan perbandingan dua representasi teks. Pengelompokan hanya melihat kira-kira awal butir. Beda hasil klaster berasal dari sedikit butir yang embedding-nya berbeda. Kata topik dan NPMI juga berbeda karena teks_bow.

## 3. BERTopic konfigurasi Tabel 3.1

n_neighbors=15, n_components=5, min_dist=0.0, min_cluster_size=10.

### Korpus A (utama)

| opsi | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity |
|---|---|---|---|---|---|---|---|---|---|
| opsi1 | 6 | 0.388 | 0.229 | 0 | 0.000 | 6 | 0.062 | 0.051 | 0.850 |
| opsi4 | 8 | 0.394 | 0.106 | 1 | 0.069 | 7 | 0.131 | 0.085 | 0.787 |

| opsi | topik min | topik maks | ARI median | ARI min | ARI terklaster | Jaccard rerata | topik persisten (J>=0,5) |
|---|---|---|---|---|---|---|---|
| opsi1 | 2 | 7 | 0.055 | 0.022 | 0.179 | 0.504 | 0.542 |
| opsi4 | 7 | 8 | 0.704 | 0.615 | 0.901 | 0.782 | 0.895 |

Per seed:

| opsi | seed | topik | outlier | ukuran topik | topik dominan 1 LHP | NPMI (teks opsi) | diversity |
|---|---|---|---|---|---|---|---|
| opsi1 | 42 | 2 | 0.106 | 149 19 | 0 | 0.062 | 0.850 |
| opsi1 | 43 | 2 | 0.090 | 149 22 | 0 | 0.055 | 0.850 |
| opsi1 | 44 | 7 | 0.394 | 29 18 15 14 13 13 12 | 1 | 0.099 | 0.800 |
| opsi1 | 45 | 7 | 0.415 | 20 19 17 16 15 12 11 | 1 | 0.160 | 0.814 |
| opsi1 | 46 | 6 | 0.388 | 43 18 14 14 14 12 | 0 | 0.059 | 0.883 |
| opsi4 | 42 | 8 | 0.367 | 18 18 17 16 15 13 12 10 | 1 | 0.133 | 0.787 |
| opsi4 | 43 | 7 | 0.404 | 24 19 18 14 13 12 12 | 1 | 0.166 | 0.814 |
| opsi4 | 44 | 7 | 0.394 | 23 18 18 16 14 13 12 | 1 | 0.131 | 0.786 |
| opsi4 | 45 | 8 | 0.404 | 19 18 14 13 13 13 12 10 | 1 | 0.117 | 0.812 |
| opsi4 | 46 | 8 | 0.362 | 20 18 17 15 14 13 12 11 | 1 | 0.131 | 0.775 |

### Korpus AB (pelengkap)

| opsi | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity |
|---|---|---|---|---|---|---|---|---|---|
| opsi1 | 4 | 0.089 | 0.730 | 1 | 0.044 | 3 | 0.129 | 0.084 | 0.812 |
| opsi4 | 4 | 0.085 | 0.734 | 1 | 0.044 | 3 | 0.105 | 0.070 | 0.780 |

| opsi | topik min | topik maks | ARI median | ARI min | ARI terklaster | Jaccard rerata | topik persisten (J>=0,5) |
|---|---|---|---|---|---|---|---|
| opsi1 | 3 | 8 | 0.150 | 0.094 | 0.285 | 0.661 | 0.635 |
| opsi4 | 3 | 8 | 0.219 | 0.108 | 0.317 | 0.644 | 0.583 |

Per seed:

| opsi | seed | topik | outlier | ukuran topik | topik dominan 1 LHP | NPMI (teks opsi) | diversity |
|---|---|---|---|---|---|---|---|
| opsi1 | 42 | 4 | 0.089 | 181 19 15 11 | 1 | 0.121 | 0.825 |
| opsi1 | 43 | 8 | 0.383 | 31 24 19 19 19 15 15 11 | 1 | 0.148 | 0.812 |
| opsi1 | 44 | 7 | 0.355 | 41 32 24 19 18 15 11 | 1 | 0.138 | 0.786 |
| opsi1 | 45 | 4 | 0.073 | 184 20 15 11 | 1 | 0.129 | 0.825 |
| opsi1 | 46 | 3 | 0.060 | 199 19 15 | 0 | 0.088 | 0.800 |
| opsi4 | 42 | 3 | 0.028 | 207 19 15 | 0 | 0.069 | 0.800 |
| opsi4 | 43 | 4 | 0.085 | 182 19 15 11 | 1 | 0.105 | 0.775 |
| opsi4 | 44 | 4 | 0.048 | 191 19 15 11 | 1 | 0.105 | 0.775 |
| opsi4 | 45 | 8 | 0.355 | 36 23 20 20 19 16 15 11 | 1 | 0.133 | 0.812 |
| opsi4 | 46 | 5 | 0.202 | 101 42 21 19 15 | 0 | 0.105 | 0.780 |

Cek reproduksi: 10/10 run Tabel 3.1 korpus A di grid penuh sama persis dengan run Tabel 3.1 sebelumnya.

## 4. Grid BERTopic korpus A (50 konfigurasi x 5 seed = 250 run)

Ambang SARAN: jumlah topik 4-20; topik terbesar <= 50%; outlier <= 40%.

| opsi | konfigurasi | lolos jumlah topik | lolos topik terbesar | lolos outlier | lolos semua |
|---|---|---|---|---|---|
| opsi1 | 25 | 16 | 16 | 20 | 11 |
| opsi4 | 25 | 16 | 17 | 22 | 14 |

ARI median di seluruh grid: min 0.055, median 0.590, maks 0.859.

Tabel lengkap:

| opsi | n_neighbors | min_cluster_size | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | ARI median | Jaccard rerata | topik persisten (J>=0,5) | lolos ambang |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opsi1 | 5 | 5 | 13 | 0.074 | 0.122 | 3 | 0.133 | 10 | 0.129 | 0.084 | 0.738 | 0.816 | 0.866 | 0.892 | ya |
| opsi1 | 5 | 8 | 8 | 0.144 | 0.191 | 0 | 0.000 | 7 | 0.162 | 0.104 | 0.800 | 0.438 | 0.785 | 0.800 | ya |
| opsi1 | 5 | 10 | 5 | 0.059 | 0.495 | 0 | 0.000 | 5 | 0.162 | 0.096 | 0.833 | 0.513 | 0.712 | 0.722 | ya |
| opsi1 | 5 | 12 | 4 | 0.101 | 0.521 | 0 | 0.000 | 4 | 0.099 | 0.085 | 0.825 | 0.678 | 0.784 | 0.900 | tidak |
| opsi1 | 5 | 15 | 3 | 0.037 | 0.697 | 0 | 0.000 | 3 | 0.097 | 0.086 | 0.833 | 0.547 | 0.761 | 0.844 | tidak |
| opsi1 | 10 | 5 | 11 | 0.138 | 0.117 | 2 | 0.080 | 9 | 0.124 | 0.077 | 0.750 | 0.739 | 0.859 | 0.939 | ya |
| opsi1 | 10 | 8 | 8 | 0.293 | 0.122 | 0 | 0.000 | 7 | 0.126 | 0.081 | 0.800 | 0.557 | 0.694 | 0.743 | ya |
| opsi1 | 10 | 10 | 4 | 0.144 | 0.596 | 1 | 0.069 | 4 | 0.100 | 0.089 | 0.750 | 0.859 | 0.769 | 0.783 | tidak |
| opsi1 | 10 | 12 | 3 | 0.207 | 0.601 | 0 | 0.000 | 3 | 0.060 | 0.059 | 0.833 | 0.425 | 0.702 | 0.750 | tidak |
| opsi1 | 10 | 15 | 2 | 0.287 | 0.617 | 0 | 0.000 | 2 | 0.065 | 0.049 | 0.850 | 0.578 | 0.858 | 1.000 | tidak |
| opsi1 | 15 | 5 | 12 | 0.197 | 0.117 | 3 | 0.149 | 8 | 0.111 | 0.075 | 0.750 | 0.664 | 0.809 | 0.900 | ya |
| opsi1 | 15 | 8 | 7 | 0.346 | 0.122 | 1 | 0.059 | 6 | 0.110 | 0.073 | 0.814 | 0.196 | 0.562 | 0.607 | ya |
| opsi1 | 15 | 10 | 6 | 0.388 | 0.229 | 0 | 0.000 | 6 | 0.062 | 0.051 | 0.850 | 0.055 | 0.504 | 0.542 | ya |
| opsi1 | 15 | 12 | 2 | 0.160 | 0.745 | 0 | 0.000 | 2 | 0.062 | 0.051 | 0.850 | 0.548 | 0.777 | 0.875 | tidak |
| opsi1 | 15 | 15 | 2 | 0.202 | 0.702 | 0 | 0.000 | 2 | 0.062 | 0.049 | 0.850 | 0.651 | 0.879 | 1.000 | tidak |
| opsi1 | 20 | 5 | 12 | 0.234 | 0.117 | 3 | 0.154 | 9 | 0.122 | 0.081 | 0.755 | 0.617 | 0.764 | 0.867 | ya |
| opsi1 | 20 | 8 | 8 | 0.404 | 0.101 | 1 | 0.064 | 7 | 0.137 | 0.085 | 0.800 | 0.654 | 0.800 | 0.915 | tidak |
| opsi1 | 20 | 10 | 7 | 0.399 | 0.160 | 1 | 0.064 | 6 | 0.130 | 0.071 | 0.800 | 0.640 | 0.694 | 0.733 | ya |
| opsi1 | 20 | 12 | 2 | 0.229 | 0.670 | 0 | 0.000 | 2 | 0.065 | 0.050 | 0.850 | 0.560 | 0.698 | 0.667 | tidak |
| opsi1 | 20 | 15 | 2 | 0.356 | 0.537 | 0 | 0.000 | 2 | 0.065 | 0.047 | 0.850 | 0.609 | 0.869 | 1.000 | tidak |
| opsi1 | 30 | 5 | 10 | 0.261 | 0.128 | 3 | 0.144 | 8 | 0.107 | 0.074 | 0.744 | 0.576 | 0.724 | 0.750 | ya |
| opsi1 | 30 | 8 | 7 | 0.420 | 0.154 | 1 | 0.053 | 6 | 0.133 | 0.075 | 0.800 | 0.598 | 0.686 | 0.721 | tidak |
| opsi1 | 30 | 10 | 6 | 0.431 | 0.170 | 1 | 0.064 | 5 | 0.120 | 0.070 | 0.800 | 0.582 | 0.655 | 0.707 | tidak |
| opsi1 | 30 | 12 | 3 | 0.431 | 0.410 | 0 | 0.000 | 2 | 0.071 | 0.055 | 0.850 | 0.366 | 0.576 | 0.567 | tidak |
| opsi1 | 30 | 15 | 2 | 0.500 | 0.415 | 0 | 0.000 | 2 | 0.071 | 0.049 | 0.900 | 0.490 | 0.778 | 1.000 | tidak |
| opsi4 | 5 | 5 | 12 | 0.048 | 0.144 | 3 | 0.112 | 10 | 0.128 | 0.090 | 0.725 | 0.853 | 0.890 | 0.951 | ya |
| opsi4 | 5 | 8 | 8 | 0.170 | 0.165 | 0 | 0.000 | 8 | 0.152 | 0.100 | 0.738 | 0.746 | 0.895 | 0.988 | ya |
| opsi4 | 5 | 10 | 6 | 0.106 | 0.356 | 0 | 0.000 | 6 | 0.158 | 0.102 | 0.800 | 0.449 | 0.725 | 0.717 | ya |
| opsi4 | 5 | 12 | 3 | 0.112 | 0.638 | 0 | 0.000 | 3 | 0.135 | 0.110 | 0.825 | 0.670 | 0.817 | 0.912 | tidak |
| opsi4 | 5 | 15 | 3 | 0.080 | 0.681 | 0 | 0.000 | 3 | 0.113 | 0.094 | 0.800 | 0.791 | 0.839 | 0.938 | tidak |
| opsi4 | 10 | 5 | 11 | 0.149 | 0.117 | 3 | 0.144 | 8 | 0.114 | 0.073 | 0.725 | 0.681 | 0.843 | 0.947 | ya |
| opsi4 | 10 | 8 | 8 | 0.324 | 0.106 | 1 | 0.059 | 7 | 0.147 | 0.087 | 0.762 | 0.582 | 0.733 | 0.771 | ya |
| opsi4 | 10 | 10 | 6 | 0.255 | 0.234 | 0 | 0.000 | 5 | 0.100 | 0.062 | 0.786 | 0.066 | 0.524 | 0.479 | ya |
| opsi4 | 10 | 12 | 2 | 0.122 | 0.777 | 0 | 0.000 | 2 | 0.065 | 0.053 | 0.900 | 0.794 | 0.776 | 0.833 | tidak |
| opsi4 | 10 | 15 | 2 | 0.176 | 0.729 | 0 | 0.000 | 2 | 0.065 | 0.053 | 0.900 | 0.535 | 0.838 | 0.909 | tidak |
| opsi4 | 15 | 5 | 12 | 0.144 | 0.117 | 4 | 0.170 | 9 | 0.104 | 0.073 | 0.731 | 0.627 | 0.761 | 0.852 | ya |
| opsi4 | 15 | 8 | 8 | 0.367 | 0.101 | 1 | 0.069 | 7 | 0.137 | 0.084 | 0.775 | 0.642 | 0.788 | 0.950 | ya |
| opsi4 | 15 | 10 | 8 | 0.394 | 0.106 | 1 | 0.069 | 7 | 0.131 | 0.085 | 0.787 | 0.704 | 0.782 | 0.895 | ya |
| opsi4 | 15 | 12 | 2 | 0.282 | 0.622 | 0 | 0.000 | 2 | 0.069 | 0.060 | 0.900 | 0.316 | 0.610 | 0.615 | tidak |
| opsi4 | 15 | 15 | 2 | 0.330 | 0.574 | 0 | 0.000 | 2 | 0.065 | 0.051 | 0.900 | 0.486 | 0.858 | 1.000 | tidak |
| opsi4 | 20 | 5 | 13 | 0.234 | 0.112 | 4 | 0.165 | 9 | 0.100 | 0.073 | 0.746 | 0.648 | 0.760 | 0.867 | ya |
| opsi4 | 20 | 8 | 7 | 0.388 | 0.128 | 1 | 0.064 | 7 | 0.122 | 0.073 | 0.787 | 0.601 | 0.745 | 0.865 | ya |
| opsi4 | 20 | 10 | 6 | 0.383 | 0.154 | 1 | 0.064 | 5 | 0.136 | 0.072 | 0.783 | 0.594 | 0.613 | 0.574 | ya |
| opsi4 | 20 | 12 | 4 | 0.468 | 0.160 | 0 | 0.000 | 4 | 0.088 | 0.060 | 0.850 | 0.141 | 0.558 | 0.500 | tidak |
| opsi4 | 20 | 15 | 2 | 0.383 | 0.521 | 0 | 0.000 | 2 | 0.065 | 0.049 | 0.900 | 0.561 | 0.842 | 1.000 | tidak |
| opsi4 | 30 | 5 | 11 | 0.298 | 0.106 | 3 | 0.133 | 8 | 0.108 | 0.077 | 0.745 | 0.608 | 0.760 | 0.900 | ya |
| opsi4 | 30 | 8 | 7 | 0.388 | 0.117 | 0 | 0.000 | 7 | 0.142 | 0.082 | 0.800 | 0.611 | 0.735 | 0.861 | ya |
| opsi4 | 30 | 10 | 6 | 0.452 | 0.128 | 1 | 0.064 | 5 | 0.117 | 0.071 | 0.800 | 0.586 | 0.655 | 0.707 | tidak |
| opsi4 | 30 | 12 | 2 | 0.346 | 0.559 | 0 | 0.000 | 2 | 0.069 | 0.052 | 0.900 | 0.171 | 0.535 | 0.464 | tidak |
| opsi4 | 30 | 15 | 2 | 0.463 | 0.441 | 0 | 0.000 | 2 | 0.068 | 0.051 | 0.900 | 0.443 | 0.600 | 0.750 | tidak |

## 5. Pembanding LDA dan NMF (korpus A, grid K)

LDA dan NMF tidak punya outlier: tiap butir diberi topik berbobot terbesar. *topik* = jumlah topik yang benar-benar mendapat dokumen. Stabilitas hanya untuk LDA (NMF deterministik). Jumlah topik dan cakupan dokumen antar-model berbeda, jadi NPMI saja tidak cukup untuk menyatakan satu model lebih baik.

### LDA

| opsi | K | topik | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | ARI median | Jaccard rerata | topik persisten (J>=0,5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| opsi1 | 4 | 4 | 0.293 | 0 | 0.000 | 4 | 0.075 | 0.051 | 0.675 | 0.187 | 0.354 | 0.125 |
| opsi1 | 5 | 5 | 0.250 | 0 | 0.000 | 5 | 0.089 | 0.070 | 0.720 | 0.203 | 0.324 | 0.120 |
| opsi1 | 6 | 6 | 0.239 | 0 | 0.000 | 6 | 0.105 | 0.063 | 0.700 | 0.153 | 0.287 | 0.083 |
| opsi1 | 7 | 7 | 0.213 | 0 | 0.000 | 7 | 0.075 | 0.059 | 0.657 | 0.132 | 0.245 | 0.029 |
| opsi1 | 8 | 8 | 0.202 | 0 | 0.000 | 8 | 0.067 | 0.057 | 0.662 | 0.114 | 0.224 | 0.013 |
| opsi1 | 9 | 9 | 0.181 | 0 | 0.000 | 9 | 0.065 | 0.057 | 0.656 | 0.128 | 0.221 | 0.000 |
| opsi1 | 10 | 10 | 0.207 | 0 | 0.000 | 10 | 0.075 | 0.059 | 0.630 | 0.116 | 0.216 | 0.010 |
| opsi1 | 11 | 11 | 0.170 | 0 | 0.000 | 11 | 0.064 | 0.058 | 0.627 | 0.128 | 0.214 | 0.000 |
| opsi1 | 12 | 12 | 0.160 | 0 | 0.000 | 11 | 0.059 | 0.067 | 0.600 | 0.116 | 0.213 | 0.000 |
| opsi4 | 4 | 4 | 0.340 | 0 | 0.000 | 4 | 0.054 | 0.048 | 0.625 | 0.132 | 0.317 | 0.050 |
| opsi4 | 5 | 5 | 0.287 | 0 | 0.000 | 5 | 0.035 | 0.043 | 0.660 | 0.138 | 0.290 | 0.020 |
| opsi4 | 6 | 6 | 0.250 | 0 | 0.000 | 6 | 0.039 | 0.047 | 0.650 | 0.126 | 0.261 | 0.017 |
| opsi4 | 7 | 7 | 0.223 | 0 | 0.000 | 7 | 0.062 | 0.053 | 0.657 | 0.137 | 0.254 | 0.000 |
| opsi4 | 8 | 8 | 0.218 | 0 | 0.000 | 8 | 0.058 | 0.048 | 0.662 | 0.148 | 0.270 | 0.050 |
| opsi4 | 9 | 9 | 0.197 | 0 | 0.000 | 9 | 0.068 | 0.053 | 0.611 | 0.186 | 0.278 | 0.044 |
| opsi4 | 10 | 10 | 0.223 | 1 | 0.027 | 9 | 0.062 | 0.058 | 0.610 | 0.147 | 0.249 | 0.050 |
| opsi4 | 11 | 11 | 0.218 | 1 | 0.032 | 10 | 0.071 | 0.055 | 0.627 | 0.165 | 0.251 | 0.036 |
| opsi4 | 12 | 12 | 0.207 | 1 | 0.032 | 11 | 0.065 | 0.054 | 0.617 | 0.159 | 0.251 | 0.042 |

### NMF

| opsi | K | topik | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity |
|---|---|---|---|---|---|---|---|---|---|
| opsi1 | 4 | 4 | 0.383 | 0 | 0.000 | 4 | 0.118 | 0.074 | 0.900 |
| opsi1 | 5 | 5 | 0.293 | 0 | 0.000 | 5 | 0.163 | 0.128 | 0.880 |
| opsi1 | 6 | 6 | 0.261 | 1 | 0.074 | 5 | 0.157 | 0.120 | 0.867 |
| opsi1 | 7 | 7 | 0.271 | 1 | 0.069 | 6 | 0.169 | 0.116 | 0.871 |
| opsi1 | 8 | 8 | 0.223 | 1 | 0.069 | 7 | 0.175 | 0.115 | 0.838 |
| opsi1 | 9 | 9 | 0.186 | 1 | 0.069 | 8 | 0.174 | 0.109 | 0.800 |
| opsi1 | 10 | 10 | 0.176 | 1 | 0.064 | 9 | 0.192 | 0.116 | 0.840 |
| opsi1 | 11 | 11 | 0.144 | 2 | 0.122 | 9 | 0.188 | 0.106 | 0.818 |
| opsi1 | 12 | 12 | 0.112 | 2 | 0.106 | 10 | 0.190 | 0.112 | 0.825 |
| opsi4 | 4 | 4 | 0.559 | 0 | 0.000 | 4 | 0.154 | 0.110 | 0.950 |
| opsi4 | 5 | 5 | 0.431 | 0 | 0.000 | 5 | 0.179 | 0.120 | 0.940 |
| opsi4 | 6 | 6 | 0.367 | 1 | 0.080 | 5 | 0.149 | 0.086 | 0.883 |
| opsi4 | 7 | 7 | 0.330 | 0 | 0.000 | 7 | 0.185 | 0.106 | 0.886 |
| opsi4 | 8 | 8 | 0.255 | 1 | 0.080 | 7 | 0.194 | 0.128 | 0.887 |
| opsi4 | 9 | 9 | 0.239 | 2 | 0.176 | 7 | 0.199 | 0.134 | 0.856 |
| opsi4 | 10 | 10 | 0.176 | 3 | 0.261 | 7 | 0.183 | 0.118 | 0.850 |
| opsi4 | 11 | 11 | 0.149 | 4 | 0.287 | 7 | 0.199 | 0.123 | 0.845 |
| opsi4 | 12 | 12 | 0.133 | 4 | 0.287 | 8 | 0.193 | 0.125 | 0.825 |

## 6. SARAN konfigurasi BERTopic menurut aturan urutan (keputusan peneliti di bagian 7)

Cara memilih: saring dengan ambang di bagian 4. Lalu urutkan dengan rata-rata peringkat atas ARI median (makin besar), outlier (makin kecil), proporsi dokumen di topik dominan 1 LHP (makin kecil), dan jumlah topik layak (makin besar). Kandidat yang hasil seed 42-nya mirip kandidat di atasnya (ARI >= 0.9) dilewati. NPMI dan diversity tidak dipakai memilih.

Ambang ditetapkan sebelum grid dilihat. Aturan urutan ditambahkan sebelum grid dijalankan, setelah hasil Tabel 3.1 terlihat. Jumlah topik yang bisa diinterpretasi hanya diukur dengan proksi (topik layak); keterbacaan isi topik belum diperiksa.

| saran | opsi | n_neighbors | min_cluster_size | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | peringkat rerata |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SARAN-1 | opsi4 | 5 | 5 | 12 | 0.048 | 0.144 | 3 | 0.112 | 10 | 0.128 | 0.090 | 0.725 | 5.12 |
| SARAN-2 | opsi1 | 5 | 5 | 13 | 0.074 | 0.122 | 3 | 0.133 | 10 | 0.129 | 0.084 | 0.738 | 6.25 |
| SARAN-3 | opsi4 | 5 | 8 | 8 | 0.170 | 0.165 | 0 | 0.000 | 8 | 0.152 | 0.100 | 0.738 | 6.38 |

| saran | topik min | topik maks | ARI median | ARI min | ARI terklaster | Jaccard rerata | topik persisten (J>=0,5) |
|---|---|---|---|---|---|---|---|
| SARAN-1 | 12 | 13 | 0.853 | 0.779 | 0.912 | 0.890 | 0.951 |
| SARAN-2 | 12 | 14 | 0.816 | 0.726 | 0.927 | 0.866 | 0.892 |
| SARAN-3 | 8 | 8 | 0.746 | 0.657 | 1.000 | 0.895 | 0.988 |

Per seed:

SARAN-1 (opsi4, n_neighbors=5, min_cluster_size=5)

| opsi | seed | topik | outlier | ukuran topik | topik dominan 1 LHP | NPMI (teks opsi) | diversity |
|---|---|---|---|---|---|---|---|
| opsi4 | 42 | 12 | 0.011 | 37 23 19 18 17 16 14 12 8 8 7 7 | 2 | 0.117 | 0.725 |
| opsi4 | 43 | 12 | 0.043 | 27 23 21 19 19 16 14 12 8 8 7 6 | 3 | 0.132 | 0.717 |
| opsi4 | 44 | 13 | 0.069 | 23 20 19 18 17 16 14 12 9 8 7 6 6 | 3 | 0.128 | 0.738 |
| opsi4 | 45 | 12 | 0.048 | 26 23 21 19 19 16 14 12 8 7 7 7 | 2 | 0.114 | 0.700 |
| opsi4 | 46 | 12 | 0.053 | 30 23 19 18 16 16 12 11 10 8 8 7 | 3 | 0.128 | 0.733 |

SARAN-2 (opsi1, n_neighbors=5, min_cluster_size=5)

| opsi | seed | topik | outlier | ukuran topik | topik dominan 1 LHP | NPMI (teks opsi) | diversity |
|---|---|---|---|---|---|---|---|
| opsi1 | 42 | 14 | 0.080 | 23 19 18 16 16 12 12 9 9 8 8 8 8 7 | 5 | 0.133 | 0.729 |
| opsi1 | 43 | 12 | 0.048 | 29 23 19 19 16 16 14 12 8 8 8 7 | 2 | 0.129 | 0.742 |
| opsi1 | 44 | 13 | 0.074 | 23 21 19 19 16 16 14 12 8 7 7 6 6 | 4 | 0.156 | 0.738 |
| opsi1 | 45 | 13 | 0.069 | 20 19 19 19 18 16 14 12 8 8 8 7 7 | 3 | 0.123 | 0.738 |
| opsi1 | 46 | 13 | 0.122 | 29 19 18 17 16 12 10 9 8 8 7 7 5 | 3 | 0.123 | 0.754 |

SARAN-3 (opsi4, n_neighbors=5, min_cluster_size=8)

| opsi | seed | topik | outlier | ukuran topik | topik dominan 1 LHP | NPMI (teks opsi) | diversity |
|---|---|---|---|---|---|---|---|
| opsi4 | 42 | 8 | 0.133 | 31 31 23 19 18 16 13 12 | 1 | 0.152 | 0.713 |
| opsi4 | 43 | 8 | 0.101 | 35 31 23 19 19 16 14 12 | 0 | 0.156 | 0.713 |
| opsi4 | 44 | 8 | 0.207 | 31 20 19 19 19 16 13 12 | 0 | 0.151 | 0.750 |
| opsi4 | 45 | 8 | 0.170 | 31 24 21 19 19 16 14 12 | 0 | 0.162 | 0.738 |
| opsi4 | 46 | 8 | 0.197 | 29 23 23 19 18 16 12 11 | 1 | 0.139 | 0.775 |

Jumlah konfigurasi lolos ambang: 25; kandidat terpilih: 3.

### Catatan atas SARAN

- Tabel 3.1 opsi1: urutan 25 dari 25 konfigurasi lolos.
- Tabel 3.1 opsi4: urutan 17 dari 25 konfigurasi lolos.
- Kemiripan SARAN-1 dan SARAN-2 (ARI, seed 42): 0.750.
- Kemiripan SARAN-1 dan SARAN-3 (ARI, seed 42): 0.784.
- Kemiripan SARAN-2 dan SARAN-3 (ARI, seed 42): 0.646.
- Kepekaan, tanpa kriteria ari_median: opsi4 nn=5 mcs=5; opsi4 nn=5 mcs=8; opsi1 nn=5 mcs=5.
- Kepekaan, tanpa kriteria prop_outlier: opsi4 nn=5 mcs=8; opsi4 nn=5 mcs=5; opsi1 nn=5 mcs=5.
- Kepekaan, tanpa kriteria prop_dok_di_topik_dominan: opsi4 nn=5 mcs=5; opsi1 nn=5 mcs=5; opsi1 nn=10 mcs=5.
- Kepekaan, tanpa kriteria n_topik_layak: opsi4 nn=5 mcs=8; opsi4 nn=5 mcs=5; opsi1 nn=5 mcs=5.
- 3 dari 3 kandidat berada di batas bawah grid (n_neighbors=5 atau min_cluster_size=5). Nilai di luar batas itu belum diuji.

## 7. Konfigurasi pilihan peneliti (01-12-2026)

- Utama: SARAN-3 (opsi4, n_neighbors=5, min_cluster_size=8), korpus A.
- Pembanding yang disimpan: SARAN-1.
- Ini keputusan peneliti, bukan hasil aturan urutan di bagian 6. Menurut aturan itu, SARAN-3 ada di bawah SARAN-1. Aturan urutan ditambahkan setelah hasil Tabel 3.1 terlihat.
- Run rujukan interpretasi: seed 42.
- LDA dan NMF pembanding: K=8, opsi4, korpus A.

### Median 5 seed (NMF: satu run)

| model | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | ARI median | Jaccard rerata |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BERTopic SARAN-3 | 8 | 0.170 | 0.165 | 0 | 0.000 | 8 | 0.152 | 0.100 | 0.738 | 0.746 | 0.895 |
| BERTopic SARAN-1 | 12 | 0.048 | 0.144 | 3 | 0.112 | 10 | 0.128 | 0.090 | 0.725 | 0.853 | 0.890 |
| LDA K=8 | 8 | 0.000 | 0.218 | 0 | 0.000 | 8 | 0.058 | 0.048 | 0.662 | 0.148 | 0.270 |
| NMF K=8 | 8 | 0.000 | 0.255 | 1 | 0.080 | 7 | 0.194 | 0.128 | 0.887 | - | - |

### Run seed 42

| model | topik | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | ukuran topik |
|---|---|---|---|---|---|---|---|---|---|---|
| BERTopic SARAN-3 | 8 | 0.133 | 0.165 | 1 | 0.069 | 7 | 0.152 | 0.099 | 0.713 | 31 31 23 19 18 16 13 12 |
| BERTopic SARAN-1 | 12 | 0.011 | 0.197 | 2 | 0.080 | 10 | 0.117 | 0.088 | 0.725 | 37 23 19 18 17 16 14 12 8 8 7 7 |
| LDA K=8 | 8 | 0.000 | 0.261 | 0 | 0.000 | 8 | 0.058 | 0.048 | 0.662 | 49 29 25 21 20 16 16 12 |
| NMF K=8 | 8 | 0.000 | 0.255 | 1 | 0.080 | 7 | 0.194 | 0.128 | 0.887 | 48 26 24 23 19 19 15 14 |

- SARAN-3 pada seed 42: 1 topik dominan satu LHP, outlier 0.133. Pada seed 42, 43, 44, 45, 46 jumlah topik dominan satu LHP berturut-turut 1, 0, 0, 0, 1; outlier 0.101-0.207. Angka median tidak sama dengan angka run rujukan.
- LDA dan NMF tidak punya outlier, jadi metriknya tidak bisa dibandingkan langsung dengan BERTopic.

## 8. Sensitivitas konfigurasi terpilih (tanpa grid)

Semua uji memakai SARAN-3 dengan 5 seed.

- `A_msl128`: hasil utama (mereproduksi grid 5/5 seed).
- `A_msl256`, `A_msl512`: korpus A dengan max_seq_length diubah.
- `AB`: korpus AB.
- `A_sens_ketatA`: periode pemeriksaan penuh dalam 2022-2025.
- `A_sens_tafsirB`: tahun terbit 2022-2025.

Tiga uji terakhir memakai max_seq_length 128 dan vocabulary per korpus. min_cluster_size tetap 8 walau ukuran korpusnya berbeda.

### Median 5 seed

| uji | butir | LHP | max_seq | butir terpotong | topik | topik min | topik maks | outlier | terbesar | topik dominan 1 LHP | dok. di topik dominan | topik layak | NPMI (teks opsi) | NPMI (teks penuh) | diversity | ARI median | Jaccard rerata |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_msl128 | 188 | 52 | 128 | 100% | 8 | 8 | 8 | 0.170 | 0.165 | 0 | 0.000 | 8 | 0.152 | 0.100 | 0.738 | 0.746 | 0.895 |
| A_msl256 | 188 | 52 | 256 | 99% | 8 | 7 | 8 | 0.213 | 0.165 | 1 | 0.059 | 7 | 0.108 | 0.074 | 0.713 | 0.586 | 0.766 |
| A_msl512 | 188 | 52 | 512 | 60% | 5 | 5 | 5 | 0.085 | 0.383 | 1 | 0.064 | 4 | 0.091 | 0.073 | 0.700 | 0.832 | 0.877 |
| AB | 248 | 63 | 128 | 100% | 12 | 11 | 12 | 0.173 | 0.121 | 2 | 0.077 | 10 | 0.104 | 0.087 | 0.727 | 0.663 | 0.808 |
| A_sens_ketatA | 129 | 39 | 128 | 100% | 6 | 5 | 6 | 0.163 | 0.310 | 1 | 0.116 | 5 | 0.148 | 0.095 | 0.800 | 0.706 | 0.905 |
| A_sens_tafsirB | 174 | 45 | 128 | 100% | 8 | 7 | 8 | 0.276 | 0.138 | 0 | 0.000 | 7 | 0.112 | 0.086 | 0.800 | 0.697 | 0.818 |

NPMI tiap korpus dihitung pada korpus rujukannya sendiri, jadi jangan dibandingkan antar-korpus.

### Jumlah topik dan ukuran per seed

| uji | seed | topik | outlier | ukuran topik | topik dominan 1 LHP |
|---|---|---|---|---|---|
| A_msl128 | 42 | 8 | 0.133 | 31 31 23 19 18 16 13 12 | 1 |
| A_msl128 | 43 | 8 | 0.101 | 35 31 23 19 19 16 14 12 | 0 |
| A_msl128 | 44 | 8 | 0.207 | 31 20 19 19 19 16 13 12 | 0 |
| A_msl128 | 45 | 8 | 0.170 | 31 24 21 19 19 16 14 12 | 0 |
| A_msl128 | 46 | 8 | 0.197 | 29 23 23 19 18 16 12 11 | 1 |
| A_msl256 | 42 | 8 | 0.245 | 26 22 20 18 15 15 14 12 | 1 |
| A_msl256 | 43 | 8 | 0.245 | 26 22 21 18 16 14 14 11 | 1 |
| A_msl256 | 44 | 8 | 0.213 | 31 26 23 17 15 14 11 11 | 2 |
| A_msl256 | 45 | 7 | 0.186 | 36 26 23 20 18 16 14 | 0 |
| A_msl256 | 46 | 7 | 0.133 | 52 26 22 20 15 14 14 | 0 |
| A_msl512 | 42 | 5 | 0.085 | 73 34 33 19 13 | 1 |
| A_msl512 | 43 | 5 | 0.080 | 72 33 30 26 12 | 1 |
| A_msl512 | 44 | 5 | 0.122 | 67 36 30 20 12 | 1 |
| A_msl512 | 45 | 5 | 0.096 | 69 37 33 19 12 | 1 |
| A_msl512 | 46 | 5 | 0.069 | 76 34 32 19 14 | 0 |
| AB | 42 | 11 | 0.161 | 30 28 27 23 21 19 15 12 12 11 10 | 1 |
| AB | 43 | 12 | 0.250 | 25 21 19 17 17 16 15 14 13 10 10 9 | 2 |
| AB | 44 | 12 | 0.218 | 27 27 26 21 16 15 14 12 10 9 9 8 | 1 |
| AB | 45 | 11 | 0.173 | 47 27 26 20 16 15 14 11 10 10 9 | 2 |
| AB | 46 | 12 | 0.149 | 34 25 23 21 17 17 15 14 13 11 11 10 | 2 |
| A_sens_ketatA | 42 | 6 | 0.171 | 39 19 15 12 11 11 | 1 |
| A_sens_ketatA | 43 | 5 | 0.054 | 65 19 15 12 11 | 1 |
| A_sens_ketatA | 44 | 6 | 0.217 | 40 15 12 12 11 11 | 2 |
| A_sens_ketatA | 45 | 6 | 0.163 | 40 19 15 12 11 11 | 1 |
| A_sens_ketatA | 46 | 6 | 0.132 | 44 19 15 12 11 11 | 1 |
| A_sens_tafsirB | 42 | 8 | 0.241 | 24 19 18 17 16 15 13 10 | 0 |
| A_sens_tafsirB | 43 | 8 | 0.276 | 20 18 17 17 15 15 14 10 | 2 |
| A_sens_tafsirB | 44 | 8 | 0.264 | 25 18 17 16 15 14 13 10 | 0 |
| A_sens_tafsirB | 45 | 7 | 0.282 | 24 21 20 18 18 12 12 | 0 |
| A_sens_tafsirB | 46 | 8 | 0.322 | 21 17 16 15 14 14 12 9 | 2 |

### Kesamaan dengan hasil utama (korpus A, 128 token)

*ARI*: seed sama, outlier dianggap satu kelompok. *terklaster*: hanya butir yang terklaster di kedua hasil. Untuk AB dan dua tafsir periode, hanya butir yang juga ada di korpus A.

| uji | butir dibandingkan | ARI seed 42 | ARI median (seed sama) | ARI min | ARI maks | ARI terklaster median | ARI median semua pasangan seed |
|---|---|---|---|---|---|---|---|
| A_msl256 | 188 | 0.253 | 0.211 | 0.160 | 0.253 | 0.381 | 0.211 |
| A_msl512 | 188 | 0.166 | 0.143 | 0.116 | 0.166 | 0.192 | 0.145 |
| AB | 188 | 0.556 | 0.485 | 0.412 | 0.556 | 0.760 | 0.485 |
| A_sens_ketatA | 129 | 0.613 | 0.583 | 0.405 | 0.613 | 0.710 | 0.563 |
| A_sens_tafsirB | 153 | 0.531 | 0.542 | 0.515 | 0.560 | 0.856 | 0.549 |

Sebagai patokan: ARI antar-seed di hasil utama sendiri mediannya 0.746, minimum 0.657.

## 9. Belum diuji

- Grid pada korpus AB (hanya Tabel 3.1) dan korpus sensitivitas (peneliti memutuskan tanpa grid baru).
- Pembanding LDA/NMF pada korpus AB dan korpus sensitivitas.
- max_seq_length 256 dan 512 baru diuji pada konfigurasi terpilih.
- n_components, min_dist, dan min_samples HDBSCAN tidak divariasikan.
- Isi dan keterbacaan topik belum diperiksa.
