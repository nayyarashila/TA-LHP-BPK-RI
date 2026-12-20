"""Sampel baca topik: 10 butir acak (seed 42) per topik BERTopic SARAN-3 (run seed 42), tanpa outlier.

Keluaran: outputs/tables/sampel_baca_topik.md. Hanya cuplikan teks, tanpa label atau kategori.
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

R = C.ROOT.as_posix() + "/"
a = pd.read_csv(R + "outputs/tables/rujukan_penetapan_seed42.csv", dtype=str)[["id_dokumen", "urutan", "topik_SARAN-3"]]
k = pd.read_csv(R + "data/processed/korpus_A.csv", dtype=str, keep_default_na=False)
m = k.merge(a, on=["id_dokumen", "urutan"], validate="1:1")
assert len(m) == len(k) == 188
m["topik"] = m["topik_SARAN-3"].astype(int)
ukuran = m.topik.value_counts().sort_index()
rapi = lambda s, n=None: re.sub(r"\s+", " ", s).strip()[:n].replace("|", "\\|")
L = ["# Sampel baca topik (BERTopic SARAN-3, run seed 42)", "",
     "Bahan baca untuk peneliti. Isinya cuplikan butir per topik, bukan label atau kategori. "
     "Butir dipilih acak (seed 42) dari tiap topik, tanpa outlier (topik -1). Topik yang berisi kurang dari 10 butir "
     "ditampilkan seluruhnya.", "",
     "Teks = 500 karakter pertama kolom `isi_model` (teks yang dimodelkan), spasi dirapikan. Judul dari kolom `judul`. "
     "Penetapan topik: `outputs/tables/rujukan_penetapan_seed42.csv`.", "",
     f"Outlier: {int((m.topik == -1).sum())} dari {len(m)} butir (tidak ditampilkan).", "",
     "| topik | ukuran | butir ditampilkan |", "|---|---|---|"]
tp = [t for t in ukuran.index if t != -1]
for t in tp:
    L.append(f"| {t} | {ukuran[t]} | {min(10, ukuran[t])} |")
for t in tp:
    g = m[m.topik == t]
    g = g.sample(n=min(10, len(g)), random_state=C.SEED).sort_values(["id_dokumen", "urutan"])
    L += ["", f"## Topik {t} (ukuran {ukuran[t]})", "",
          "| topik | id butir | LHP | judul temuan | 500 karakter pertama |", "|---|---|---|---|---|"]
    for r in g.itertuples():
        L.append(f"| {t} | {r.id_dokumen}#{r.urutan} | {r.id_dokumen} | {rapi(r.judul)} | {rapi(r.isi_model, 500)} |")
Path(R + "outputs/tables/sampel_baca_topik.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
print(ukuran.to_dict())
