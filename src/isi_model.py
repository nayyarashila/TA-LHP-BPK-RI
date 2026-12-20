"""Kolom isi_model: isi yang dibersihkan dari teks tempelan milik bagian lain, untuk preprocessing.
Keputusan peneliti 29-11-2026: kolom `isi` TIDAK diubah.

Titik potong per butir: src/resources/potong_isi_model.csv (posisi akhir/awal, indeks karakter, baris penanda).
Sumbernya butir yang ditandai batas_ok = tidak saat pelabelan, diperiksa satu per satu (aturan judul bagian
berikutnya + 15 titik manual). Pemotongan hanya diterapkan bila teks pada indeks itu persis diawali baris penanda.
Pemeriksaan: kutipan_pokok (wajib) serta kutipan kondisi/sebab-akibat harus tetap ditemukan di isi_model.
Keluaran: data/processed/isi_model.csv, outputs/tables/cek_isi_model.md (tanpa teks dan label butir).
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from kutipan import KOSONG, cocok, varian  # noqa: E402


def main():
    t = pd.read_csv(C.TEMUAN_CSV, dtype=str, keep_default_na=False)
    p = pd.read_csv(C.RESOURCES_DIR / "potong_isi_model.csv", dtype=str, keep_default_na=False)
    f = pd.read_csv(C.PROCESSED_DIR / "label_final.csv", dtype=str, keep_default_na=False)
    peta = {(r.id_dokumen, r.urutan): r for r in p.itertuples()}
    assert len(peta) == len(p), "kunci ganda di potong_isi_model.csv"
    rows = []
    for r in t.itertuples():
        isi, dibuang, posisi = r.isi, 0, ""
        x = peta.pop((r.id_dokumen, r.urutan), None)
        if x is not None:
            i = int(x.indeks_karakter)
            assert isi[i:].startswith(x.baris_penanda), f"penanda tidak cocok: {r.id_dokumen} u{r.urutan}"
            baru = isi[:i] if x.posisi == "akhir" else isi[i:]
            dibuang, posisi, isi = len(isi) - len(baru.strip()), x.posisi, baru.strip()
        assert isi, f"isi_model kosong: {r.id_dokumen} u{r.urutan}"
        rows.append({"id_dokumen": r.id_dokumen, "urutan": r.urutan, "isi_model": isi,
                     "panjang_isi": len(r.isi), "panjang_isi_model": len(isi), "karakter_dibuang": dibuang,
                     "posisi_potong": posisi})
    assert not peta, f"baris potong tanpa butir: {list(peta)[:3]}"
    m = pd.DataFrame(rows)
    gab = m.merge(f[["id_dokumen", "urutan", "kutipan_pokok", "kutipan_kondisi", "kutipan_sebab_akibat"]],
                  on=["id_dokumen", "urutan"], validate="1:1")
    hilang = {k: [] for k in ("kutipan_pokok", "kutipan_kondisi", "kutipan_sebab_akibat")}
    for r in gab[gab.karakter_dibuang > 0].itertuples():
        v = varian(r.isi_model)
        for k in hilang:
            q = getattr(r, k).strip()
            if q not in KOSONG and cocok(q, v) == "GAGAL":
                hilang[k].append((r.id_dokumen, r.urutan))
    for k, daftar in hilang.items():
        s = set(daftar)
        m[f"{k}_hilang"] = ["ya" if (a, b) in s else "tidak" for a, b in zip(m.id_dokumen, m.urutan)]
    m.to_csv(C.PROCESSED_DIR / "isi_model.csv", index=False, encoding="utf-8")

    d = m[m.karakter_dibuang > 0]
    L = ["# Cek isi_model", "", "Dibuat oleh `src/isi_model.py`. Kolom `isi` tidak diubah.", "",
         f"- Butir: {len(m)}; dipotong: {len(d)} butir di {d.id_dokumen.nunique()} dokumen "
         f"(akhir {int((d.posisi_potong == 'akhir').sum())}, awal {int((d.posisi_potong == 'awal').sum())})",
         f"- Karakter dibuang: {int(d.karakter_dibuang.sum()):,} (median {int(d.karakter_dibuang.median())}, "
         f"maksimum {int(d.karakter_dibuang.max()):,})",
         f"- Sumber titik potong: " + ", ".join(f"{a}={b}" for a, b in p.sumber.value_counts().items())]
    for k, daftar in hilang.items():
        L.append(f"- {k} tidak lagi ditemukan di isi_model: {len(daftar)} butir"
                 + ("" if not daftar else " -> " + "; ".join(f"{a} u{b}" for a, b in daftar)))
    (C.TABLES_DIR / "cek_isi_model.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
