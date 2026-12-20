"""Path dan parameter proyek (satu tempat). Lihat pedoman kerja proyek bagian 3 dan 6."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# --- Data ---
RAW_PDF_DIR = ROOT / "data" / "raw_pdf"
INTERIM_DIR = ROOT / "data" / "interim"
PROCESSED_DIR = ROOT / "data" / "processed"

TEMUAN_MENTAH_CSV = INTERIM_DIR / "temuan_mentah.csv"
TEMUAN_CSV = INTERIM_DIR / "temuan.csv"

# --- Dokumen acuan (nama file asli di docs/, tidak diganti) ---
DOCS_DIR = ROOT / "docs"
PROPOSAL_PDF = DOCS_DIR / "REVISI PROPOSAL-TA-NAYYARA ASHILA.pdf"
PEDOMAN_PDF = DOCS_DIR / "PEDOMAN-PENYUSUNAN-TUGAS-AKHIR-2022-ITS.pdf"
FLAG_TEMUAN_MENTAH = DOCS_DIR / "flag_temuan_mentah.csv"
VERSI_ATURAN = "v6_triase"

# --- Sumber daya dan keluaran ---
RESOURCES_DIR = ROOT / "src" / "resources"
OUTPUTS_DIR = ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"
MODELS_DIR = OUTPUTS_DIR / "models"

# --- Jumlah butir total hasil ekstraksi (langkah 1). Dipakai di semua cek kelengkapan. ---
N_BUTIR = 1024  # 1.023 dari temuan_mentah.csv + 1 ekstraksi ulang (A.4.010 temuan 3.1); lihat LOG.md
N_DOKUMEN = 94

# --- Parameter umum ---
SEED = 42
N_SAMPEL_CEK_EKSTRAKSI = 10
AMBANG_TRIASE_PER_1000 = 1.0  # >= 1 kata TI per 1.000 karakter = prioritas (pedoman kerja proyek bag. 7)

# ---------------------------------------------------------------- Preprocessing (pedoman kerja proyek bag. 6.3)
KORPUS = {"A": PROCESSED_DIR / "korpus_A.csv", "AB": PROCESSED_DIR / "korpus_AB.csv"}  # korpus kerja
TEKS_DIR = PROCESSED_DIR / "teks"
OPSI = ("opsi1", "opsi4")
OPSI1_KATA = 150
OPSI4_KATA_AWAL = 90
OPSI4_MAKS_KALIMAT = 8
OPSI4_MAKS_KATA_PER_KALIMAT = 60   # pembatas "kalimat" yang sebenarnya tabel/daftar panjang
MIN_DOKUMEN_SUMBER = 3             # token/ngram harus muncul di >= 3 LHP berbeda

# ---------------------------------------------------------------- BERTopic (Tabel 3.1 proposal) dan grid
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TABEL31 = {"n_neighbors": 15, "n_components": 5, "min_dist": 0.0, "min_cluster_size": 10}
NGRAM = (1, 2)
GRID_MIN_CLUSTER_SIZE = (5, 8, 10, 12, 15)
GRID_N_NEIGHBORS = (5, 10, 15, 20, 30)
SEEDS = (42, 43, 44, 45, 46)
TOP_N_KATA = 10

# ---------------------------------------------------------------- Pembanding
GRID_K = tuple(range(4, 13))
LDA_PASSES = 20

# ---------------------------------------------------------------- Aturan SARAN konfigurasi (ditetapkan 29-11-2026,
# sebelum hasil grid dilihat). Semua pada median 5 seed. NPMI dan diversity dilaporkan, tidak dipakai memilih.
SARAN_JUMLAH_TOPIK = (4, 20)       # rentang jumlah topik yang masih dapat ditelaah satu per satu
SARAN_MAKS_TOPIK_TERBESAR = 0.50   # proporsi dokumen pada topik terbesar
SARAN_MAKS_OUTLIER = 0.40
SARAN_MIN_UKURAN_TOPIK = 5         # topik "layak ditelaah": ukuran >= 5 dan tidak didominasi satu LHP (> 50%)
SARAN_ARI_DUPLIKAT = 0.90          # dua kandidat yang hasil seed-42-nya semirip ini dianggap sama
# Urutan kandidat yang lolos ambang (ditambahkan 01-12-2026, SEBELUM grid dijalankan; hasil Tabel 3.1 sudah terlihat):
# rata-rata peringkat atas empat kriteria berbobot sama (True = makin besar makin baik); seri -> ARI lebih tinggi,
# lalu outlier lebih rendah. Kandidat dari opsi1 dan opsi4 diurutkan bersama.
SARAN_KRITERIA = {"ari_median": True, "prop_outlier": False, "prop_dok_di_topik_dominan": False,
                  "n_topik_layak": True}
SARAN_N_KANDIDAT = 3

# ---------------------------------------------------------------- Keputusan peneliti 01-12-2026 (lihat LOG.md)
# Dipilih peneliti, BUKAN hasil aturan urutan SARAN (SARAN-1 berperingkat lebih tinggi menurut aturan itu).
PILIHAN = {"nama": "SARAN-3", "opsi": "opsi4", "n_neighbors": 5, "min_cluster_size": 8}      # utama, korpus A
PEMBANDING_BERTOPIC = {"nama": "SARAN-1", "opsi": "opsi4", "n_neighbors": 5, "min_cluster_size": 5}
SEED_RUJUKAN = 42                  # run yang dipakai untuk bahan interpretasi
K_PEMBANDING = 8                   # LDA dan NMF, korpus A, opsi4
SENS_MAX_SEQ_LENGTH = (256, 512)   # korpus A; utama = bawaan model (128)
KORPUS_SENS = {"A_sens_ketatA": PROCESSED_DIR / "korpus_A_sens_ketatA.csv",
               "A_sens_tafsirB": PROCESSED_DIR / "korpus_A_sens_tafsirB.csv"}
# 13 butir validasi yang independen (7 butir lainnya, yang tidak sepenuhnya independen: B02, B03, B09, B10, B16, B19,
# B20). Analisis tambahan; hasil utama tetap 20 butir.
VALIDASI_SUBSET_MURNI = ("B01", "B04", "B05", "B06", "B07", "B08", "B11", "B12", "B13", "B14", "B15", "B17", "B18")
