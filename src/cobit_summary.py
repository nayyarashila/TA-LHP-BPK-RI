"""Rekap pemetaan COBIT 2019 hasil isian peneliti (pedoman kerja proyek bag. 6.9).

  python src/cobit_summary.py [--input outputs/tables/bahan_interpretasi_isian.xlsx]

Skrip ini HANYA menghitung dan menyajikan apa yang sudah ditulis peneliti di sheet `ringkasan`
(kolom label_topik, kategori, domain_cobit, proses_cobit, fase_masalah). Skrip tidak memberi label,
kategori, atau pemetaan. Pemetaan adalah tingkat topik (run seed rujukan), bukan butir dan bukan instansi.

Aturan format isian (diperiksa dulu; bila ada yang salah, skrip berhenti dan TIDAK menulis keluaran):
  domain_cobit      satu atau lebih dari EDM/APO/BAI/DSS/MEA, dipisah ';'
  proses_cobit      kode proses (mis. APO14), dipisah ';'; kode harus ada di src/resources/cobit_proses.csv;
                    tiap domain di domain_cobit punya minimal satu proses; tiap proses berada di domain itu
  fase_masalah      satu atau lebih 'Fase (DOMAIN)' dipisah ';', mis. 'Perencanaan (APO); Operasional (DSS)'.
                    Fase yang dikenal: Pengarahan (EDM), Perencanaan (APO), Pembangunan/penerapan (BAI),
                    Operasional (DSS), Pemantauan (MEA). Domain di tanda kurung harus cocok dengan fasenya.

Pemeriksaan konsistensi (PERINGATAN, bukan galat): domain yang diturunkan dari fase_masalah dibandingkan dengan
domain_cobit. Bila berbeda, skrip mencatatnya di keluaran; peneliti memutuskan menyesuaikan salah satunya atau
menjelaskan perbedaan itu di kolom catatan.

Hitungan multi-domain: topik yang disebut di dua domain dihitung di kedua domain, sehingga jumlah butir per domain
dihitung ganda dan TIDAK menjumlah ke 100%. Kolom `n_topik_domain_pertama` memberi hitungan tanpa ganda
(hanya domain yang ditulis pertama).

Keluaran (outputs/tables/): cobit_per_topik.csv, cobit_per_domain.csv, cobit_per_proses.csv,
cobit_kategori_x_domain.csv, cobit_matriks_topik_domain.csv, ringkasan_cobit.md
         (outputs/figures/): cobit_domain.png, cobit_matriks.png
"""
import argparse
import re
import sys
import textwrap
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

XLSX = C.TABLES_DIR / "bahan_interpretasi_isian.xlsx"
SHEET = "ringkasan"
RESOURCE = C.RESOURCES_DIR / "cobit_proses.csv"
DOMAIN = ["EDM", "APO", "BAI", "DSS", "MEA"]
NAMA_DOMAIN = {
    "EDM": "Evaluate, Direct and Monitor",
    "APO": "Align, Plan and Organize",
    "BAI": "Build, Acquire and Implement",
    "DSS": "Deliver, Service and Support",
    "MEA": "Monitor, Evaluate and Assess",
}
WAJIB = ["id_topik", "ukuran", "label_topik", "kategori", "domain_cobit", "proses_cobit", "fase_masalah"]
RE_KODE = re.compile(r"^(EDM|APO|BAI|DSS|MEA)\d{2}$")
FASE_DOMAIN = {"Pengarahan": "EDM", "Perencanaan": "APO", "Pembangunan/penerapan": "BAI",
               "Operasional": "DSS", "Pemantauan": "MEA"}
RE_FASE = re.compile(r"^([A-Za-z/]+)\s*\(\s*(EDM|APO|BAI|DSS|MEA)\s*\)$")
WARNA = "#3B6E9E"      # satu warna (satu seri per panel); makna bukan dari warna
TEKS = "#333333"


def _pisah(s):
    return [x.strip() for x in str(s).split(";") if x.strip()]


def baca_proses():
    return pd.read_csv(RESOURCE, dtype=str)


def baca_ringkasan(path):
    df = pd.read_excel(path, sheet_name=SHEET, dtype=str)
    return df


def parse_dan_validasi(df, proses):
    """Mengembalikan (baris_terurai, daftar_galat). Tidak mengubah isi isian."""
    galat = []
    kode_ok = dict(zip(proses.kode, proses.domain))
    hilang = [k for k in WAJIB if k not in df.columns]
    if hilang:
        return [], [f"kolom tidak ada di sheet {SHEET}: {hilang}"]
    if any(str(c).startswith("saran_") for c in df.columns):
        pass  # kolom saran, bila masih ada, diabaikan
    baris = []
    ids = set()
    for _, r in df.iterrows():
        t = str(r["id_topik"]).strip()
        tag = f"topik {t}"
        if t in ids:
            galat.append(f"{tag}: id_topik ganda")
        ids.add(t)
        try:
            ukuran = int(float(r["ukuran"]))
        except (TypeError, ValueError):
            galat.append(f"{tag}: ukuran bukan angka ({r['ukuran']!r})")
            ukuran = 0
        for k in ("label_topik", "kategori", "domain_cobit", "proses_cobit", "fase_masalah"):
            if pd.isna(r[k]) or not str(r[k]).strip():
                galat.append(f"{tag}: kolom {k} kosong")
        dom = _pisah(r["domain_cobit"]) if not pd.isna(r["domain_cobit"]) else []
        pro = _pisah(r["proses_cobit"]) if not pd.isna(r["proses_cobit"]) else []
        for d in dom:
            if d not in DOMAIN:
                galat.append(f"{tag}: domain_cobit memuat {d!r}, bukan salah satu {DOMAIN} (kode proses harus di proses_cobit)")
        if len(set(dom)) != len(dom):
            galat.append(f"{tag}: domain_cobit memuat domain ganda")
        for p in pro:
            if not RE_KODE.match(p):
                galat.append(f"{tag}: proses_cobit memuat {p!r}, format kode salah (contoh APO14)")
            elif p not in kode_ok:
                galat.append(f"{tag}: proses {p} tidak ada di 40 objective COBIT 2019")
            elif kode_ok[p] not in dom:
                galat.append(f"{tag}: proses {p} berada di domain {kode_ok[p]} yang tidak tercantum di domain_cobit")
        if len(set(pro)) != len(pro):
            galat.append(f"{tag}: proses_cobit memuat kode ganda")
        for d in dom:
            if d in DOMAIN and not any(p.startswith(d) for p in pro):
                galat.append(f"{tag}: domain {d} tidak punya kode proses di proses_cobit")
        fase = {}
        f = "" if pd.isna(r["fase_masalah"]) else str(r["fase_masalah"]).strip()
        for seg in _pisah(f):
            m = RE_FASE.match(seg)
            if not m:
                galat.append(f"{tag}: fase_masalah segmen {seg!r} tidak sesuai format 'Fase (DOMAIN)'")
                continue
            nama_f, d = m.group(1), m.group(2)
            if nama_f not in FASE_DOMAIN:
                galat.append(f"{tag}: fase {nama_f!r} tidak dikenal; pilihan {list(FASE_DOMAIN)}")
            elif FASE_DOMAIN[nama_f] != d:
                galat.append(f"{tag}: fase {nama_f} berpasangan dengan {FASE_DOMAIN[nama_f]}, bukan {d}")
            elif nama_f in fase:
                galat.append(f"{tag}: fase {nama_f} ditulis dua kali")
            else:
                fase[nama_f] = d
        baris.append({"id_topik": t, "ukuran": ukuran, "label_topik": r["label_topik"], "kategori": r["kategori"],
                      "domain": dom, "proses": pro, "fase": fase,
                      "catatan": "" if "catatan" not in df.columns or pd.isna(r.get("catatan")) else str(r["catatan"])})
    return baris, galat


def _sel(d, b):
    """Status sel matriks: domain+fase (sejalan), domain (tanpa fase), fase (belum di domain_cobit), atau kosong."""
    di, fs = d in b["domain"], d in b["fase"].values()
    return "domain+fase" if di and fs else "domain saja" if di else "fase saja" if fs else ""


def cek_fase(baris):
    """Daftar topik yang domain turunan fase_masalah-nya berbeda dari domain_cobit (peringatan, bukan galat)."""
    out = []
    for b in baris:
        dom, fs = set(b["domain"]), set(b["fase"].values())
        if dom != fs:
            out.append({"id_topik": b["id_topik"], "domain_cobit": "; ".join(b["domain"]),
                        "domain_dari_fase": "; ".join(d for d in DOMAIN if d in fs) or "-",
                        "fase_tanpa_domain": "; ".join(d for d in DOMAIN if d in fs - dom) or "-",
                        "domain_tanpa_fase": "; ".join(d for d in DOMAIN if d in dom - fs) or "-"})
    return pd.DataFrame(out, columns=["id_topik", "domain_cobit", "domain_dari_fase", "fase_tanpa_domain",
                                      "domain_tanpa_fase"])


def hitung(baris, proses, n_korpus):
    n_klaster = sum(b["ukuran"] for b in baris)
    n_outlier = n_korpus - n_klaster
    per_topik = pd.DataFrame([{
        "id_topik": b["id_topik"], "ukuran": b["ukuran"], "label_topik": b["label_topik"], "kategori": b["kategori"],
        "domain_cobit": "; ".join(b["domain"]), "proses_cobit": "; ".join(b["proses"]),
        "fase_masalah": "; ".join(f"{n} ({d})" for n, d in b["fase"].items()),
        "jumlah_domain": len(b["domain"]),
    } for b in baris])

    rd = []
    for d in DOMAIN:
        di = [b for b in baris if d in b["domain"]]
        fs = [b for b in baris if d in b["fase"].values()]
        pr = sorted({p for b in di for p in b["proses"] if p.startswith(d)})
        pertama = [b for b in baris if b["domain"] and b["domain"][0] == d]
        n_but = sum(b["ukuran"] for b in di)
        rd.append({"domain": d, "nama": NAMA_DOMAIN[d], "n_topik": len(di),
                   "id_topik": "; ".join(b["id_topik"] for b in di) or "-",
                   "n_butir_dalam_topik_ganda": n_but,
                   "persen_dari_butir_terklaster": round(100 * n_but / n_klaster, 1) if n_klaster else 0.0,
                   "n_proses_berbeda": len(pr), "proses": "; ".join(pr) or "-",
                   "n_topik_domain_pertama": len(pertama),
                   "n_topik_fase": len(fs), "id_topik_fase": "; ".join(b["id_topik"] for b in fs) or "-"})
    per_domain = pd.DataFrame(rd)

    nama = dict(zip(proses.kode, proses.nama))
    rp = []
    for k in proses.kode:
        di = [b for b in baris if k in b["proses"]]
        if di:
            rp.append({"kode": k, "nama": nama[k], "domain": k[:3], "n_topik_proses": len(di),
                       "id_topik_proses": "; ".join(b["id_topik"] for b in di) or "-"})
    per_proses = pd.DataFrame(rp)

    kat = {}
    for b in baris:
        row = kat.setdefault(b["kategori"], {d: 0 for d in DOMAIN} | {"n_topik": 0})
        row["n_topik"] += 1
        for d in b["domain"]:
            row[d] += 1
    kat_dom = pd.DataFrame([{"kategori": k, **v} for k, v in kat.items()])

    mat = pd.DataFrame([{"id_topik": b["id_topik"], "ukuran": b["ukuran"],
                         **{d: _sel(d, b) for d in DOMAIN}}
                        for b in baris])
    return {"n_klaster": n_klaster, "n_outlier": n_outlier, "per_topik": per_topik, "per_domain": per_domain,
            "per_proses": per_proses, "kat_dom": kat_dom, "matriks": mat, "cek_fase": cek_fase(baris)}


def md_tabel(df):
    kol = list(df.columns)
    out = ["| " + " | ".join(kol) + " |", "|" + "|".join("---" for _ in kol) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[k]).replace("|", "/").replace("\n", " ") for k in kol) + " |")
    return "\n".join(out)


def gambar(h, baris, folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEKS,
                         "axes.labelcolor": TEKS, "xtick.color": TEKS, "ytick.color": TEKS})
    pd_ = h["per_domain"]
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
    for a, kol, jud, mx in ((ax[0], "n_topik", "Jumlah topik", len(baris)),
                            (ax[1], "n_butir_dalam_topik_ganda", "Jumlah butir dalam topik\n(dihitung ganda pada topik multi-domain)",
                             None)):
        y = list(range(len(DOMAIN)))
        v = pd_[kol].tolist()
        a.barh(y, v, color=WARNA, height=0.55)
        a.set_yticks(y)
        a.set_yticklabels(DOMAIN)
        a.set_ylim(len(DOMAIN) - 0.5, -0.5)   # idempotent: EDM di atas, MEA di bawah
        a.set_title(jud, fontsize=10, loc="left")
        top = max(v) if max(v) > 0 else 1
        a.set_xlim(0, top * 1.18)
        for yi, vi in zip(y, v):
            a.text(vi + top * 0.02, yi, str(vi), va="center", fontsize=9)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.spines["left"].set_color("#999999")
        a.spines["bottom"].set_color("#999999")
        a.tick_params(length=0)
        a.set_xticks([])
        a.spines["bottom"].set_visible(False)
    fig.text(0.01, 0.01, f"Pemetaan tingkat topik, BERTopic SARAN-3 korpus A, seed {C.SEED_RUJUKAN}. "
             f"{h['n_klaster']} butir terklaster di {len(baris)} topik; {h['n_outlier']} butir outlier tidak dipetakan.",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(folder / "cobit_domain.png", dpi=200)
    plt.close(fig)

    # matriks topik x domain
    n = len(baris)
    fig, a = plt.subplots(figsize=(9.5, 0.55 * n + 1.8))
    for i, b in enumerate(baris):
        for j, d in enumerate(DOMAIN):
            if d in b["domain"] and d in b["fase"].values():
                a.scatter(j, i, s=260, marker="s", color=WARNA, zorder=3)
            elif d in b["domain"]:
                a.scatter(j, i, s=260, marker="s", color=WARNA, alpha=0.45, zorder=3)
            elif d in b["fase"].values():
                a.scatter(j, i, s=200, marker="s", facecolor="white", edgecolor=WARNA, linewidth=1.6, zorder=3)
    a.set_xticks(range(len(DOMAIN)))
    a.set_xticklabels(DOMAIN)
    a.xaxis.tick_top()
    a.set_yticks(range(n))
    a.set_yticklabels(["T%s  %s (n=%d)" % (b["id_topik"], textwrap.shorten(b["label_topik"], 52, placeholder="..."), b["ukuran"])
                       for b in baris], fontsize=8.5)
    a.set_xlim(-0.6, len(DOMAIN) - 0.4)
    a.set_ylim(n - 0.5, -0.5)
    for s in a.spines.values():
        s.set_visible(False)
    a.tick_params(length=0)
    a.grid(axis="y", color="#E3E3E3", linewidth=0.8, zorder=0)
    a.set_axisbelow(True)
    leg = [Line2D([0], [0], marker="s", color="w", markerfacecolor=WARNA, markersize=10,
                  label="domain dicantumkan dan sejalan dengan fase masalah"),
           Line2D([0], [0], marker="s", color="w", markerfacecolor=WARNA, alpha=0.45, markersize=10,
                  label="domain dicantumkan tanpa fase pendukung"),
           Line2D([0], [0], marker="s", color="w", markerfacecolor="white", markeredgecolor=WARNA, markeredgewidth=1.6,
                  markersize=10, label="fase ada, domain belum dicantumkan")]
    a.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(folder / "cobit_matriks.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def tulis_md(h, baris, path, sumber):
    pdom = h["per_domain"][["domain", "nama", "n_topik", "id_topik", "n_butir_dalam_topik_ganda",
                            "persen_dari_butir_terklaster", "n_topik_domain_pertama", "n_topik_fase"]]
    pro = h["per_proses"][["kode", "nama", "n_topik_proses", "id_topik_proses"]]
    top = h["per_topik"][["id_topik", "ukuran", "label_topik", "kategori", "domain_cobit", "proses_cobit",
                          "fase_masalah"]]
    cf = h["cek_fase"]
    cek_md = (md_tabel(cf) if len(cf) else "Semua topik: domain dari `fase_masalah` sama dengan `domain_cobit`.")
    n = len(baris)
    teks = f"""# Rekap pemetaan COBIT 2019 (angka agregat)

Dibuat oleh `src/cobit_summary.py` dari `{sumber}` (sheet `{SHEET}`). Skrip hanya menghitung isian peneliti; label topik, kategori, dan pemetaan ke domain/proses COBIT ditulis oleh peneliti, bukan oleh model atau skrip.

## Apa yang dipetakan

- Unit pemetaan: **topik** hasil BERTopic SARAN-3 (korpus A, opsi4, n_neighbors=5, min_cluster_size=8), run seed {C.SEED_RUJUKAN}. Bukan butir, bukan instansi, bukan seluruh LHP BPK RI.
- {n} topik memuat {h['n_klaster']} butir; {h['n_outlier']} butir outlier (topik -1) tidak dipetakan.
- Satu topik boleh dipetakan ke lebih dari satu domain. Topik multi-domain dihitung di setiap domainnya, jadi **jumlah butir per domain dihitung ganda dan kolom persen tidak menjumlah ke 100%**. Kolom `n_topik_domain_pertama` memberi hitungan tanpa ganda (hanya domain yang ditulis pertama, urutan penulisan tidak dinyatakan sebagai peringkat).
- Pemetaan ini bukan pengukuran capability atau maturity dan bukan penilaian kepatuhan terhadap COBIT 2019. Kode proses menunjukkan proses COBIT yang paling dekat dengan isi topik, bukan pelanggaran atas proses itu.
- Nama dan domain proses mengikuti ISACA, COBIT 2019 Framework: Introduction and Methodology (2018), Figure 5.1 (hlm. 33-35) dan subbab 4.2 (hlm. 20). Praktik per proses (dokumen Governance and Management Objectives) belum dipakai.

## 1. Distribusi per domain

{md_tabel(pdom)}

`n_topik` = topik yang mencantumkan domain itu di `domain_cobit`. `n_topik_fase` = topik yang mencantumkan domain itu lewat `fase_masalah`.

## 2. Proses yang dicantumkan

{md_tabel(pro)}

## 3. Pemetaan per topik

{md_tabel(top)}

## 4. Kategori x domain (jumlah topik)

{md_tabel(h['kat_dom'])}

Kategori ditulis peneliti sebagai teks bebas, jadi tiap nilai berbeda dihitung sebagai satu kelompok.

## 5. Konsistensi fase masalah dan domain

Fase masalah (Perencanaan = APO, Pembangunan/penerapan = BAI, Operasional = DSS, Pemantauan = MEA, Pengarahan = EDM) dibaca peneliti dari butir-butir topik. Tabel berikut memuat topik yang domain turunan fasenya berbeda dari `domain_cobit`; perbedaan itu perlu diselaraskan atau dijelaskan di kolom `catatan`.

{cek_md}

## Batas interpretasi

- Hasil menggambarkan satu run (seed {C.SEED_RUJUKAN}) pada korpus A ({h['n_klaster'] + h['n_outlier']} butir). Pada seed lain, jumlah dan isi topik bisa berubah (lihat `ringkasan_pemodelan.md`, ARI antar-seed SARAN-3 median 0,746).
- Beberapa topik dibentuk oleh objek (mis. nama instansi atau jenis layanan), bukan oleh jenis kelemahan; alasan pemetaan, fase, dan batasnya per topik ada di kolom `catatan` file isian.
- Satu pemeta; belum ada pemeta kedua dan belum ada uji kesepakatan, jadi pemetaan ini tidak boleh disebut tervalidasi.
- Distribusi di atas tidak boleh dibaca sebagai peringkat kelemahan tata kelola per domain.

Grafik: `outputs/figures/cobit_domain.png`, `outputs/figures/cobit_matriks.png`.
"""
    path.write_text(teks, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=XLSX)
    ap.add_argument("--tanpa-gambar", action="store_true")
    a = ap.parse_args()

    proses = baca_proses()
    if len(proses) != 40 or proses.kode.duplicated().any():
        sys.exit(f"{RESOURCE.name} harus memuat 40 kode unik (ada {len(proses)}).")
    df = baca_ringkasan(a.input)
    baris, galat = parse_dan_validasi(df, proses)
    n_korpus = len(pd.read_csv(C.KORPUS["A"], dtype=str))
    if not galat:
        n_klaster = sum(b["ukuran"] for b in baris)
        try:
            n_out_sheet = len(pd.read_excel(a.input, sheet_name="outlier", dtype=str))
        except Exception:
            n_out_sheet = None
        if n_out_sheet is not None and n_out_sheet != n_korpus - n_klaster:
            galat.append(f"jumlah butir tidak cocok: korpus A {n_korpus} - topik {n_klaster} = {n_korpus - n_klaster}, "
                         f"tetapi sheet outlier berisi {n_out_sheet} baris")
    if galat:
        print(f"GALAT FORMAT ({len(galat)}); tidak ada keluaran ditulis:")
        for g in galat:
            print("  -", g)
        sys.exit(1)

    h = hitung(baris, proses, n_korpus)
    C.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    for nama, df_ in (("cobit_per_topik", h["per_topik"]), ("cobit_per_domain", h["per_domain"]),
                      ("cobit_per_proses", h["per_proses"]), ("cobit_kategori_x_domain", h["kat_dom"]),
                      ("cobit_matriks_topik_domain", h["matriks"])):
        df_.to_csv(C.TABLES_DIR / f"{nama}.csv", index=False, encoding="utf-8-sig")
    tulis_md(h, baris, C.TABLES_DIR / "ringkasan_cobit.md", a.input.name)
    if not a.tanpa_gambar:
        gambar(h, baris, C.FIGURES_DIR)
    print(f"OK: {len(baris)} topik, {h['n_klaster']} butir terklaster, {h['n_outlier']} outlier; format lolos.")
    print(h["per_domain"][["domain", "n_topik", "n_butir_dalam_topik_ganda", "n_topik_domain_pertama",
                           "n_topik_fase"]].to_string(index=False))
    if len(h["cek_fase"]):
        print(f"PERINGATAN: {len(h['cek_fase'])} topik punya domain dari fase_masalah yang berbeda dari domain_cobit:")
        print(h["cek_fase"].to_string(index=False))
    else:
        print("Konsistensi fase dan domain: semua topik sejalan.")


if __name__ == "__main__":
    main()
