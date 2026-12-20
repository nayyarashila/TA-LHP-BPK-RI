"""Ukuran keterbatasan sampel validasi (keputusan peneliti 29-11-2026): sebaran butir korpus kerja menurut kelompok
panjang isi dan distribusi kategori_kelayakan di tiap kelompok. Angka agregat saja.
Keluaran: outputs/tables/keterbatasan_sampel_validasi.md"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

KEL = ["<= 15.000", "15.001-30.000", "> 30.000"]


def tabel(g, judul):
    g = g.assign(kel=pd.cut(g.panjang_isi.astype(int), [0, 15000, 30000, 10**9], labels=KEL))
    n = len(g)
    L = [f"## {judul} (n = {n})", "", "| kelompok panjang isi (karakter) | butir | % korpus |", "|---|---|---|"]
    for k in KEL:
        x = (g.kel == k).sum()
        L.append(f"| {k} | {x} | {x / n * 100:.1f}% |")
    kat = [k for k in ["kuat", "borderline_bisa_dipakai", "borderline_lemah", "tidak"] if (g.kategori_kelayakan == k).any()]
    L += ["", "Distribusi kategori_kelayakan di tiap kelompok (jumlah dan % dalam kelompok):", "",
          "| kelompok | " + " | ".join(kat) + " |", "|---|" + "---|" * len(kat)]
    for k in KEL:
        s = g[g.kel == k]
        L.append(f"| {k} | " + " | ".join(
            f"{(s.kategori_kelayakan == c).sum()} ({(s.kategori_kelayakan == c).mean() * 100:.0f}%)" for c in kat) + " |")
    return L + [""]


def main():
    f = pd.read_csv(C.PROCESSED_DIR / "label_final.csv", dtype=str, keep_default_na=False)
    kerja = f[f.cakupan_kerja == "ya"]
    L = ["# Keterbatasan sampel validasi: panjang butir", "",
         "Sampel validasi 20 butir hanya mencakup isi <= 30.000 karakter (16 butir <= 15.000; 4 butir 15.001-30.000). "
         "Dibuat oleh `src/keterbatasan_sampel.py`.", ""]
    L += tabel(kerja, "Seluruh butir dalam cakupan korpus kerja, semua kategori (populasi sampel)")
    L += tabel(kerja[kerja.masuk_korpus_A == "ya"], "Korpus kerja A (butir yang dimodelkan)")
    L += tabel(kerja[kerja.masuk_korpus_AB == "ya"], "Korpus kerja AB")
    (C.TABLES_DIR / "keterbatasan_sampel_validasi.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
