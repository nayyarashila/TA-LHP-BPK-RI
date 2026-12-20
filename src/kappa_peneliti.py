"""Kesepakatan peneliti dan label otomatis (validasi peneliti, butir c), untuk sampel 20 butir.

  python src/kappa_peneliti.py                      -> hitung dan tampilkan saja
  python src/kappa_peneliti.py --tulis-laporan      -> HANYA setelah peneliti menyatakan validasi selesai: simpan
                                                       hasil_validasi.json dan perbandingan_validasi.csv di
                                                       data/interim/keandalan/
Ukuran, masing-masing dengan CI 95% bootstrap (seed 42, 2.000 ulangan):
  persen sepakat dan Cohen kappa 4 kelas; persen sepakat dan kappa biner masuk-korpus_A
  (kuat + borderline_bisa_dipakai = ya); matriks konfusi (CI per sel).
Sampel berstrata seimbang (5 per kategori label otomatis) dan dibatasi panjang butir, sehingga angka ini berlaku untuk sampel,
bukan perkiraan populasi.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from kesepakatan import di_korpus_a, kesepakatan  # noqa: E402

N_BOOT = 2000
XLSX = C.TABLES_DIR / "sampel_validasi_peneliti.xlsx"           # lembar isian peneliti
KUNCI = C.INTERIM_DIR / "keandalan" / "kunci_validasi_20.csv"   # label otomatis dan stratum
KATEGORI = ["kuat", "borderline_bisa_dipakai", "borderline_lemah", "tidak"]


def matriks_ci(pe, ag):
    """Matriks konfusi (baris = peneliti, kolom = label otomatis) + CI bootstrap per sel."""
    idx = {k: i for i, k in enumerate(KATEGORI)}
    r = np.array([idx[x] for x in pe])
    c = np.array([idx[x] for x in ag])

    def hitung(ii):
        m = np.zeros((4, 4), dtype=int)
        np.add.at(m, (r[ii], c[ii]), 1)
        return m
    rng = np.random.default_rng(C.SEED)
    boot = np.stack([hitung(rng.integers(0, len(r), len(r))) for _ in range(N_BOOT)])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return hitung(np.arange(len(r))).tolist(), lo.tolist(), hi.tolist()


def hitung_semua(xlsx, kunci):
    x = pd.read_excel(xlsx, sheet_name="Validasi", dtype=str, keep_default_na=False)
    k = pd.read_csv(kunci, dtype=str, keep_default_na=False)
    m = k.merge(x[["kode", "label_peneliti", "catatan"]], on="kode", validate="1:1")
    assert len(m) == len(k) == len(x), "kode di lembar isian tidak cocok dengan kunci"
    m["label_peneliti"] = m.label_peneliti.str.strip()
    kosong = m[~m.label_peneliti.isin(KATEGORI)]
    if len(kosong):
        sys.exit(f"label_peneliti belum diisi atau tidak dikenal pada: {sorted(kosong.kode)}")
    pe, ag = m.label_peneliti, m.kategori_otomatis
    ukur = {"kategori_kelayakan (4 kelas)": kesepakatan(list(pe), list(ag), n_boot=N_BOOT),
            "masuk korpus_A (ya/tidak)": kesepakatan(list(pe.map(di_korpus_a)), list(ag.map(di_korpus_a)), n_boot=N_BOOT)}
    mat, lo, hi = matriks_ci(pe, ag)
    s = m[m.kode.isin(C.VALIDASI_SUBSET_MURNI)]
    assert len(s) == len(C.VALIDASI_SUBSET_MURNI), "kode subset tidak lengkap di lembar validasi"
    pe_s, ag_s = s.label_peneliti, s.kategori_otomatis
    subset = {"kode": list(C.VALIDASI_SUBSET_MURNI), "n": len(s), "ukuran": {
        "kategori_kelayakan (4 kelas)": kesepakatan(list(pe_s), list(ag_s), n_boot=N_BOOT),
        "masuk korpus_A (ya/tidak)": kesepakatan(list(pe_s.map(di_korpus_a)), list(ag_s.map(di_korpus_a)),
                                                 n_boot=N_BOOT)},
        "matriks_baris_peneliti_kolom_otomatis": [[int(((pe_s == a) & (ag_s == b)).sum()) for b in KATEGORI]
                                               for a in KATEGORI]}
    return m, {"dibuat": dt.datetime.now().isoformat(timespec="seconds"), "n": len(m), "ukuran": ukur,
               "subset_murni": subset,
               "urutan_kelas": KATEGORI, "matriks_baris_peneliti_kolom_otomatis": mat, "matriks_ci_bawah": lo,
               "matriks_ci_atas": hi, "catatan_kosong": int((m.catatan.str.strip() == "").sum())}


def tampil(out):
    print(f"n = {out['n']}; butir tanpa catatan: {out['catatan_kosong']}")
    for nama, u in out["ukuran"].items():
        print(f"{nama}: sepakat {u['sepakat']}/{u['n']} = {u['persen']}% (CI {u['persen_ci']}); "
              f"kappa {u['kappa']} (CI {u['kappa_ci']})")
    print("matriks konfusi (baris = peneliti, kolom = label otomatis) [CI 95% per sel]; urutan:", out["urutan_kelas"])
    for i, nama in enumerate(out["urutan_kelas"]):
        sel = [f"{out['matriks_baris_peneliti_kolom_otomatis'][i][j]} [{out['matriks_ci_bawah'][i][j]:g}-"
               f"{out['matriks_ci_atas'][i][j]:g}]" for j in range(4)]
        print(f"  {nama:25} " + " | ".join(sel))


def tampil_subset(s):
    print(f"subset {s['n']} butir ({', '.join(s['kode'])}):")
    for nama, u in s["ukuran"].items():
        print(f"  {nama}: sepakat {u['sepakat']}/{u['n']} = {u['persen']}% (CI {u['persen_ci']}); "
              f"kappa {u['kappa']} (CI {u['kappa_ci']})")
    for nama, r in zip(KATEGORI, s["matriks_baris_peneliti_kolom_otomatis"]):
        print(f"  {nama:25} {r}")


def main(xlsx, kunci, tulis):
    m, out = hitung_semua(xlsx, kunci)
    tampil(out)
    tampil_subset(out["subset_murni"])
    if tulis:
        assert Path(xlsx) == XLSX and Path(kunci) == KUNCI, "--tulis-laporan hanya untuk berkas validasi asli"
        d = C.INTERIM_DIR / "keandalan"
        (d / "hasil_validasi.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        m.to_csv(d / "perbandingan_validasi.csv", index=False, encoding="utf-8")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default=str(XLSX))
    ap.add_argument("--kunci", default=str(KUNCI))
    ap.add_argument("--tulis-laporan", action="store_true")
    a = ap.parse_args()
    main(a.xlsx, a.kunci, a.tulis_laporan)
