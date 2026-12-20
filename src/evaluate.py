"""Ringkasan evaluasi pemodelan (pedoman kerja proyek bag. 6.6-6.7) dan SARAN konfigurasi BERTopic. HANYA ANGKA AGREGAT.

  python src/evaluate.py

Dijalankan setelah src/model_bertopic.py (--korpus A, dan --korpus AB --hanya-tabel31), src/model_baseline.py,
src/sensitivitas.py, dan src/kappa_peneliti.py --tulis-laporan.
Aturan SARAN (ambang dan urutan) ada di config.py. Tidak membaca label, kata topik, atau teks butir.
Keluaran: outputs/tables/ringkasan_pemodelan.md, saran_konfigurasi.csv, saring_konfigurasi.csv
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402
from laporan_pilihan import bagian_pilihan  # noqa: E402

KUNCI = ["opsi", "n_neighbors", "min_cluster_size"]


def baca(nama):
    return pd.read_csv(C.TABLES_DIR / nama)


def tabel(d, kolom):
    """kolom: list (nama kolom, judul, format)."""
    L = ["| " + " | ".join(j for _, j, _ in kolom) + " |", "|" + "---|" * len(kolom)]
    for _, r in d.iterrows():
        L.append("| " + " | ".join("-" if pd.isna(r[k]) else format(r[k], f) for k, _, f in kolom) + " |")
    return L


METRIK = [("n_topik", "topik", ".0f"), ("prop_outlier", "outlier", ".3f"), ("prop_topik_terbesar", "terbesar", ".3f"),
          ("n_topik_dominan_1lhp", "topik dominan 1 LHP", ".0f"),
          ("prop_dok_di_topik_dominan", "dok. di topik dominan", ".3f"), ("n_topik_layak", "topik layak", ".0f"),
          ("npmi_opsi", "NPMI (teks opsi)", ".3f"), ("npmi_penuh", "NPMI (teks penuh)", ".3f"),
          ("diversity", "diversity", ".3f")]
STABIL = [("ari_median", "ARI median", ".3f"), ("ari_min", "ARI min", ".3f"),
          ("ari_terklaster_median", "ARI terklaster", ".3f"), ("jaccard_rerata", "Jaccard rerata", ".3f"),
          ("prop_topik_persisten_j05", "topik persisten (J>=0,5)", ".3f")]
ID = [("opsi", "opsi", ""), ("n_neighbors", "n_neighbors", ".0f"), ("min_cluster_size", "min_cluster_size", ".0f")]
PER_SEED = [("opsi", "opsi", ""), ("seed", "seed", ".0f"), ("n_topik", "topik", ".0f"),
            ("prop_outlier", "outlier", ".3f"), ("ukuran_topik", "ukuran topik", ""),
            ("n_topik_dominan_1lhp", "topik dominan 1 LHP", ".0f"), ("npmi_opsi", "NPMI (teks opsi)", ".3f"),
            ("diversity", "diversity", ".3f")]


def saring(k):
    lo, hi = C.SARAN_JUMLAH_TOPIK
    k = k.copy()
    k["lolos_jumlah_topik"] = k.n_topik.between(lo, hi)
    k["lolos_topik_terbesar"] = k.prop_topik_terbesar <= C.SARAN_MAKS_TOPIK_TERBESAR
    k["lolos_outlier"] = k.prop_outlier <= C.SARAN_MAKS_OUTLIER
    k["lolos_semua"] = k[["lolos_jumlah_topik", "lolos_topik_terbesar", "lolos_outlier"]].all(axis=1)
    return k


def pilih_saran(k, assign, kriteria=C.SARAN_KRITERIA, n=C.SARAN_N_KANDIDAT, ambang_mirip=C.SARAN_ARI_DUPLIKAT):
    """Urutkan kandidat lolos menurut rata-rata peringkat; buang yang hasil seed-42-nya mirip kandidat terpilih."""
    e = k[k.lolos_semua].copy()
    if not len(e):
        return e, []
    for kol, besar_baik in kriteria.items():
        e[f"peringkat_{kol}"] = e[kol].round(10).rank(ascending=not besar_baik, method="average")
    e["peringkat_rerata"] = e[[f"peringkat_{x}" for x in kriteria]].mean(axis=1)
    e = e.sort_values(["peringkat_rerata", "ari_median", "prop_outlier"], ascending=[True, False, True],
                      kind="stable")
    a42 = assign[assign.seed == C.SEED]
    label = {key: g.sort_values(["id_dokumen", "urutan"]).topik.to_numpy() for key, g in a42.groupby(KUNCI)}
    pilih, lewati = [], []
    for r in e.itertuples():
        key = (r.opsi, r.n_neighbors, r.min_cluster_size)
        mirip = [(p, adjusted_rand_score(label[p], label[key])) for p in pilih]
        mirip = [(p, v) for p, v in mirip if v >= ambang_mirip]
        if mirip:
            lewati.append((key, *mirip[0]))
            continue
        pilih.append(key)
        if len(pilih) == n:
            break
    urut = pd.DataFrame(pilih, columns=KUNCI)
    s = urut.merge(e, on=KUNCI, how="left", validate="1:1")
    s.insert(0, "saran", [f"SARAN-{i}" for i in range(1, len(s) + 1)])
    return s, lewati


def catatan_saran(k, assign, saran):
    """Posisi Tabel 3.1, kemiripan antar-kandidat, kepekaan urutan, dan kedudukan di tepi grid."""
    semua, _ = pilih_saran(k, assign, n=len(k), ambang_mirip=2.0)
    L = []
    for o in C.OPSI:
        pos = np.flatnonzero((semua.opsi == o) & (semua.n_neighbors == C.TABEL31["n_neighbors"])
                             & (semua.min_cluster_size == C.TABEL31["min_cluster_size"]))
        L.append(f"- Tabel 3.1 {o}: " + (f"urutan {pos[0] + 1} dari {len(semua)} konfigurasi lolos."
                                         if len(pos) else "tidak lolos ambang."))
    a42 = assign[assign.seed == C.SEED]
    label = {key: g.sort_values(["id_dokumen", "urutan"]).topik.to_numpy() for key, g in a42.groupby(KUNCI)}
    for x, y in itertools.combinations(saran.itertuples(), 2):
        v = adjusted_rand_score(*(label[(r.opsi, r.n_neighbors, r.min_cluster_size)] for r in (x, y)))
        L.append(f"- Kemiripan {x.saran} dan {y.saran} (ARI, seed {C.SEED}): {v:.3f}.")
    for buang in C.SARAN_KRITERIA:
        sisa = {q: v for q, v in C.SARAN_KRITERIA.items() if q != buang}
        t, _ = pilih_saran(k, assign, kriteria=sisa)
        L.append(f"- Kepekaan, tanpa kriteria {buang}: " + "; ".join(
            f"{r.opsi} nn={r.n_neighbors} mcs={r.min_cluster_size}" for r in t.itertuples()) + ".")
    tepi = int(((saran.n_neighbors == min(C.GRID_N_NEIGHBORS))
                | (saran.min_cluster_size == min(C.GRID_MIN_CLUSTER_SIZE))).sum())
    L.append(f"- {tepi} dari {len(saran)} kandidat berada di batas bawah grid (n_neighbors={min(C.GRID_N_NEIGHBORS)} "
             f"atau min_cluster_size={min(C.GRID_MIN_CLUSTER_SIZE)}). Nilai di luar batas itu belum diuji.")
    return L


def info_embedding(korpus, assign):
    a, b = (np.load(C.MODELS_DIR / f"emb_{korpus}_{o}.npy") for o in C.OPSI)
    sama = np.isclose(a, b, rtol=0, atol=1e-6).all(axis=1)
    silang = []
    for (nn, mcs, seed), g in assign.groupby(["n_neighbors", "min_cluster_size", "seed"]):
        x, y = (g[g.opsi == o].sort_values(["id_dokumen", "urutan"]).topik.to_numpy() for o in C.OPSI)
        silang.append(adjusted_rand_score(x, y))
    return int(sama.sum()), len(a), np.asarray(silang)


def main():
    run, k = baca("bertopic_run_A.csv"), baca("bertopic_konfigurasi_A.csv")
    run31, k31 = baca("bertopic_run_A_tabel31.csv"), baca("bertopic_konfigurasi_A_tabel31.csv")
    prun, pk = baca("pembanding_run_A.csv"), baca("pembanding_konfigurasi_A.csv")
    ab_run, ab_k = baca("bertopic_run_AB_tabel31.csv"), baca("bertopic_konfigurasi_AB_tabel31.csv")
    assign = pd.read_csv(C.MODELS_DIR / "bertopic_assign_A.csv", dtype={"urutan": str})
    n_seed = len(C.SEEDS)
    assert len(k) == len(C.OPSI) * len(C.GRID_N_NEIGHBORS) * len(C.GRID_MIN_CLUSTER_SIZE)
    assert len(run) == len(k) * n_seed and not run.duplicated(KUNCI + ["seed"]).any()
    assert len(pk) == len(C.OPSI) * len(C.GRID_K) * 2
    assert len(prun) == len(C.OPSI) * len(C.GRID_K) * (n_seed + 1)

    # reproduksi: baris Tabel 3.1 di grid penuh harus sama dengan run Tabel 3.1 sebelumnya
    gab = run31.merge(run, on=["korpus", "seed"] + KUNCI, suffixes=("_a", "_b"), validate="1:1")
    angka = ["n_topik", "prop_outlier", "prop_topik_terbesar", "npmi_opsi", "npmi_penuh", "diversity"]
    cocok = int(np.logical_and.reduce([np.isclose(gab[f"{c}_a"], gab[f"{c}_b"]) for c in angka]
                                      + [gab.ukuran_topik_a == gab.ukuran_topik_b]).sum())

    k = saring(k)
    k.to_csv(C.TABLES_DIR / "saring_konfigurasi.csv", index=False, encoding="utf-8")
    saran, lewati = pilih_saran(k, assign)
    saran.to_csv(C.TABLES_DIR / "saran_konfigurasi.csv", index=False, encoding="utf-8")
    n_sama, n_dok, silang = info_embedding("A", assign)
    emb =json.loads((C.TABLES_DIR / "embedding_A.json").read_text(encoding="utf-8"))
    pra = baca("ringkasan_preprocessing.csv")

    val = json.loads((C.INTERIM_DIR / "keandalan" / "hasil_validasi.json").read_text(encoding="utf-8"))
    v4, v2 = (val["ukuran"][x]["kappa"] for x in ("kategori_kelayakan (4 kelas)", "masuk korpus_A (ya/tidak)"))
    L = ["# Ringkasan pemodelan (angka agregat)", "",
         "Dibuat oleh `src/evaluate.py`. Isinya hanya angka, tanpa kata topik, teks, atau label butir. Topik hasil "
         "model bukan kategori kelemahan tata kelola. Satu metrik saja tidak dipakai untuk menyatakan satu model "
         "lebih unggul.", "",
         f"Label kelayakan korpus sudah divalidasi peneliti pada sampel {val['n']} butir "
         f"({val['n'] - val['subset_murni']['n']} di antaranya tidak sepenuhnya independen): kappa "
         f"4 kelas {v4:.2f}, kappa biner masuk korpus_A {v2:.2f} (`laporan_keandalan.md` bagian 5). Label korpus tidak "
         "diubah sesudahnya.", "",
         f"Angka BERTopic dan LDA per konfigurasi adalah median {n_seed} seed ({', '.join(map(str, C.SEEDS))}). "
         f"NMF (nndsvd) dijalankan sekali (seed {C.SEED}).", "",
         "Arti kolom:", "",
         "- *terbesar*: proporsi dokumen di topik terbesar.",
         "- *topik dominan 1 LHP*: topik yang > 50% dokumennya dari satu LHP.",
         f"- *topik layak*: ukuran >= {C.SARAN_MIN_UKURAN_TOPIK} dan tidak dominan 1 LHP.",
         "- *ARI*: dihitung antar semua pasangan seed; outlier dianggap satu kelompok.",
         "- *ARI terklaster*: hanya dokumen yang terklaster di kedua seed.",
         "- *Jaccard*: kecocokan terbaik tiap topik dengan topik di seed lain.",
         "", "## 1. Data masukan", ""]
    L += tabel(pra, [("korpus", "korpus", ""), ("opsi", "opsi", ""), ("dokumen", "butir", "d"), ("lhp", "LHP", "d"),
                     ("kata_embedding_median", "kata (median)", "d"), ("token_bow_median", "token BoW (median)", "d"),
                     ("unigram_sesudah_saring", "unigram", "d"), ("bigram_sesudah_saring", "bigram", "d")])
    L += ["", "## 2. Embedding: pemotongan 128 token", "",
          f"- Model: `{C.EMBEDDING_MODEL}`; max_seq_length {emb[C.OPSI[0]]['max_seq_length']} token."]
    for o in C.OPSI:
        L.append(f"- {o}: median {emb[o]['token_median']} token (maks {emb[o]['token_maks']}); "
                 f"{emb[o]['prop_terpotong']:.0%} butir terpotong.")
    c = emb["cosine_opsi1_vs_opsi4"]
    L += [f"- Embedding opsi1 dan opsi4 identik pada {n_sama}/{n_dok} butir (toleransi 1e-6); cosine median "
          f"{c['median']:.4f}, minimum {c['min']:.4f}.",
          f"- ARI hasil klaster opsi1 vs opsi4, konfigurasi dan seed sama ({len(silang)} pasangan): "
          f"median {np.median(silang):.3f}, minimum {silang.min():.3f}, maksimum {silang.max():.3f}.",
          "- Karena itu, opsi1 vs opsi4 pada BERTopic bukan perbandingan dua representasi teks. Pengelompokan hanya "
          "melihat kira-kira awal butir. Beda hasil klaster berasal dari sedikit butir yang embedding-nya berbeda. "
          "Kata topik dan NPMI juga berbeda karena teks_bow.", "",
          "## 3. BERTopic konfigurasi Tabel 3.1", "",
          f"n_neighbors={C.TABEL31['n_neighbors']}, n_components={C.TABEL31['n_components']}, "
          f"min_dist={C.TABEL31['min_dist']}, min_cluster_size={C.TABEL31['min_cluster_size']}.", ""]
    for judul, kk, rr in [("Korpus A (utama)", k31, run31), ("Korpus AB (pelengkap)", ab_k, ab_run)]:
        L += [f"### {judul}", ""]
        L += tabel(kk, [("opsi", "opsi", "")] + METRIK)
        L += [""] + tabel(kk, [("opsi", "opsi", ""), ("n_topik_min", "topik min", ".0f"),
                               ("n_topik_maks", "topik maks", ".0f")] + STABIL)
        L += ["", "Per seed:", ""] + tabel(rr, PER_SEED) + [""]
    L += [f"Cek reproduksi: {cocok}/{len(gab)} run Tabel 3.1 korpus A di grid penuh sama persis dengan run Tabel 3.1 "
          "sebelumnya.", "", f"## 4. Grid BERTopic korpus A ({len(k)} konfigurasi x {n_seed} seed = {len(run)} run)", "",
          f"Ambang SARAN: jumlah topik {C.SARAN_JUMLAH_TOPIK[0]}-{C.SARAN_JUMLAH_TOPIK[1]}; topik terbesar <= "
          f"{C.SARAN_MAKS_TOPIK_TERBESAR:.0%}; outlier <= {C.SARAN_MAKS_OUTLIER:.0%}.", "",
          "| opsi | konfigurasi | lolos jumlah topik | lolos topik terbesar | lolos outlier | lolos semua |",
          "|---|---|---|---|---|---|"]
    for o, g in k.groupby("opsi"):
        L.append(f"| {o} | {len(g)} | {g.lolos_jumlah_topik.sum()} | {g.lolos_topik_terbesar.sum()} | "
                 f"{g.lolos_outlier.sum()} | {g.lolos_semua.sum()} |")
    L += ["", f"ARI median di seluruh grid: min {k.ari_median.min():.3f}, median {k.ari_median.median():.3f}, "
          f"maks {k.ari_median.max():.3f}.", "", "Tabel lengkap:", ""]
    L += tabel(k.assign(lolos=k.lolos_semua.map({True: "ya", False: "tidak"})),
               ID + METRIK + [STABIL[0], STABIL[3], STABIL[4], ("lolos", "lolos ambang", "")])
    L += ["", "## 5. Pembanding LDA dan NMF (korpus A, grid K)", "",
          "LDA dan NMF tidak punya outlier: tiap butir diberi topik berbobot terbesar. *topik* = jumlah topik yang "
          "benar-benar mendapat dokumen. Stabilitas hanya untuk LDA (NMF deterministik). Jumlah topik dan cakupan "
          "dokumen antar-model berbeda, jadi NPMI saja tidak cukup untuk menyatakan satu model lebih baik.", ""]
    for m in ("LDA", "NMF"):
        g = pk[pk.model == m]
        L += [f"### {m}", ""]
        L += tabel(g, [("opsi", "opsi", ""), ("K", "K", ".0f")] + [x for x in METRIK if x[0] != "prop_outlier"]
                   + ([STABIL[0], STABIL[3], STABIL[4]] if m == "LDA" else []))
        L += [""]
    L += ["## 6. SARAN konfigurasi BERTopic menurut aturan urutan (keputusan peneliti di bagian 7)", "",
          "Cara memilih: saring dengan ambang di bagian 4. Lalu urutkan dengan rata-rata peringkat atas ARI median "
          "(makin besar), outlier (makin kecil), proporsi dokumen di topik dominan 1 LHP (makin kecil), dan jumlah "
          f"topik layak (makin besar). Kandidat yang hasil seed {C.SEED}-nya mirip kandidat di atasnya (ARI >= "
          f"{C.SARAN_ARI_DUPLIKAT}) dilewati. NPMI dan diversity tidak dipakai memilih.", "",
          "Ambang ditetapkan sebelum grid dilihat. Aturan urutan ditambahkan sebelum grid dijalankan, setelah hasil "
          "Tabel 3.1 terlihat. Jumlah topik yang bisa diinterpretasi hanya diukur dengan proksi (topik layak); "
          "keterbacaan isi topik belum diperiksa.", ""]
    if len(saran):
        L += tabel(saran, [("saran", "saran", "")] + ID + METRIK + [("peringkat_rerata", "peringkat rerata", ".2f")])
        L += [""] + tabel(saran, [("saran", "saran", ""), ("n_topik_min", "topik min", ".0f"),
                                  ("n_topik_maks", "topik maks", ".0f")] + STABIL)
        L += ["", "Per seed:", ""]
        for r in saran.itertuples():
            g = run[(run.opsi == r.opsi) & (run.n_neighbors == r.n_neighbors)
                    & (run.min_cluster_size == r.min_cluster_size)]
            L += [f"{r.saran} ({r.opsi}, n_neighbors={r.n_neighbors}, min_cluster_size={r.min_cluster_size})", ""]
            L += tabel(g, PER_SEED) + [""]
    L.append(f"Jumlah konfigurasi lolos ambang: {int(k.lolos_semua.sum())}; kandidat terpilih: {len(saran)}.")
    for key, p, v in lewati:
        L.append(f"- Dilewati {key[0]} nn={key[1]} mcs={key[2]}: mirip {p[0]} nn={p[1]} mcs={p[2]} (ARI {v:.3f}).")
    L += ["", "### Catatan atas SARAN", ""] + catatan_saran(k, assign, saran)
    L += [""] + bagian_pilihan(run, k, pk, prun, baca, tabel, METRIK, STABIL)
    L += ["## 9. Belum diuji", "",
          "- Grid pada korpus AB (hanya Tabel 3.1) dan korpus sensitivitas (peneliti memutuskan tanpa grid baru).",
          "- Pembanding LDA/NMF pada korpus AB dan korpus sensitivitas.",
          "- max_seq_length 256 dan 512 baru diuji pada konfigurasi terpilih.",
          "- n_components, min_dist, dan min_samples HDBSCAN tidak divariasikan.",
          "- Isi dan keterbacaan topik belum diperiksa."]
    (C.TABLES_DIR / "ringkasan_pemodelan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"reproduksi Tabel 3.1: {cocok}/{len(gab)}; lolos ambang: {int(k.lolos_semua.sum())}/{len(k)}; "
          f"saran: {len(saran)}; embedding identik {n_sama}/{n_dok}")


if __name__ == "__main__":
    main()
