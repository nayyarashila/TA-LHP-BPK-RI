"""Bagian 7-8 ringkasan_pemodelan.md: konfigurasi pilihan peneliti (01-12-2026), pembanding, dan sensitivitas.
Hanya angka agregat. Dipanggil oleh src/evaluate.py; memerlukan keluaran src/sensitivitas.py.
"""
import pandas as pd

import config as C


def bagian_pilihan(run, k, pk, prun, baca, tabel, METRIK, STABIL):
    n_seed = len(C.SEEDS)
    s_run, s_k, s_b = (baca(f"sensitivitas_{x}.csv") for x in ("run", "konfigurasi", "banding"))
    pilihan = [C.PILIHAN, C.PEMBANDING_BERTOPIC]

    def cocok(d, c):
        return d[(d.opsi == c["opsi"]) & (d.n_neighbors == c["n_neighbors"])
                 & (d.min_cluster_size == c["min_cluster_size"])]

    def baseline(d):
        d = d[(d.opsi == C.PILIHAN["opsi"]) & (d.K == C.K_PEMBANDING)]
        return d.assign(model=d.model + f" K={C.K_PEMBANDING}")

    L = ["## 7. Konfigurasi pilihan peneliti (01-12-2026)", "",
         f"- Utama: {C.PILIHAN['nama']} ({C.PILIHAN['opsi']}, n_neighbors={C.PILIHAN['n_neighbors']}, "
         f"min_cluster_size={C.PILIHAN['min_cluster_size']}), korpus A.",
         f"- Pembanding yang disimpan: {C.PEMBANDING_BERTOPIC['nama']}.",
         f"- Ini keputusan peneliti, bukan hasil aturan urutan di bagian 6. Menurut aturan itu, {C.PILIHAN['nama']} "
         f"ada di bawah {C.PEMBANDING_BERTOPIC['nama']}. Aturan urutan ditambahkan setelah hasil Tabel 3.1 terlihat.",
         f"- Run rujukan interpretasi: seed {C.SEED_RUJUKAN}.",
         f"- LDA dan NMF pembanding: K={C.K_PEMBANDING}, {C.PILIHAN['opsi']}, korpus A.", "",
         f"### Median {n_seed} seed (NMF: satu run)", ""]
    kol = [("model", "model", "")] + METRIK
    med = pd.concat([cocok(k, c).assign(model=f"BERTopic {c['nama']}") for c in pilihan] + [baseline(pk)])
    L += tabel(med, kol + [STABIL[0], STABIL[3]])
    satu = pd.concat([cocok(run[run.seed == C.SEED_RUJUKAN], c).assign(model=f"BERTopic {c['nama']}")
                      for c in pilihan] + [baseline(prun[prun.seed == C.SEED_RUJUKAN])])
    L += ["", f"### Run seed {C.SEED_RUJUKAN}", ""]
    L += tabel(satu, kol + [("ukuran_topik", "ukuran topik", "")])
    r = cocok(run, C.PILIHAN)
    r42 = r[r.seed == C.SEED_RUJUKAN].iloc[0]
    L += ["", f"- {C.PILIHAN['nama']} pada seed {C.SEED_RUJUKAN}: {r42.n_topik_dominan_1lhp:.0f} topik dominan satu LHP, "
          f"outlier {r42.prop_outlier:.3f}. Pada seed {', '.join(map(str, r.seed))} jumlah topik dominan satu LHP "
          f"berturut-turut {', '.join(str(int(x)) for x in r.n_topik_dominan_1lhp)}; outlier "
          f"{r.prop_outlier.min():.3f}-{r.prop_outlier.max():.3f}. Angka median tidak sama dengan angka run rujukan.",
          "- LDA dan NMF tidak punya outlier, jadi metriknya tidak bisa dibandingkan langsung dengan BERTopic.",
          "", "## 8. Sensitivitas konfigurasi terpilih (tanpa grid)", "",
          f"Semua uji memakai {C.PILIHAN['nama']} dengan {n_seed} seed.", "",
          "- `A_msl128`: hasil utama (mereproduksi grid 5/5 seed).",
          "- `A_msl256`, `A_msl512`: korpus A dengan max_seq_length diubah.",
          "- `AB`: korpus AB.",
          "- `A_sens_ketatA`: periode pemeriksaan penuh dalam 2022-2025.",
          "- `A_sens_tafsirB`: tahun terbit 2022-2025.", "",
          "Tiga uji terakhir memakai max_seq_length 128 dan vocabulary per korpus. min_cluster_size tetap "
          f"{C.PILIHAN['min_cluster_size']} walau ukuran korpusnya berbeda.", "",
          "### Median 5 seed", ""]
    L += tabel(s_k, [("uji", "uji", ""), ("butir", "butir", "d"), ("lhp", "LHP", "d"),
                     ("max_seq_length", "max_seq", "d"), ("prop_terpotong", "butir terpotong", ".0%"), METRIK[0],
                     ("n_topik_min", "topik min", ".0f"), ("n_topik_maks", "topik maks", ".0f")]
               + METRIK[1:] + [STABIL[0], STABIL[3]])
    L += ["", "NPMI tiap korpus dihitung pada korpus rujukannya sendiri, jadi jangan dibandingkan antar-korpus.",
          "", "### Jumlah topik dan ukuran per seed", ""]
    L += tabel(s_run, [("uji", "uji", ""), ("seed", "seed", "d"), ("n_topik", "topik", "d"),
                       ("prop_outlier", "outlier", ".3f"), ("ukuran_topik", "ukuran topik", ""),
                       ("n_topik_dominan_1lhp", "topik dominan 1 LHP", "d")])
    L += ["", "### Kesamaan dengan hasil utama (korpus A, 128 token)", "",
          "*ARI*: seed sama, outlier dianggap satu kelompok. *terklaster*: hanya butir yang terklaster di kedua "
          "hasil. Untuk AB dan dua tafsir periode, hanya butir yang juga ada di korpus A.", ""]
    g = s_b.groupby("uji", sort=False).agg(
        butir_sama=("butir_sama", "first"), ari_median=("ari", "median"), ari_min=("ari", "min"),
        ari_maks=("ari", "max"), terklaster=("ari_terklaster", "median"),
        silang=("ari_median_semua_pasangan_seed", "first")).reset_index()
    g = g.merge(s_b[s_b.seed == C.SEED_RUJUKAN][["uji", "ari"]].rename(columns={"ari": "rujukan"}), on="uji",
                validate="1:1")
    L += tabel(g, [("uji", "uji", ""), ("butir_sama", "butir dibandingkan", "d"),
                   ("rujukan", f"ARI seed {C.SEED_RUJUKAN}", ".3f"), ("ari_median", "ARI median (seed sama)", ".3f"),
                   ("ari_min", "ARI min", ".3f"), ("ari_maks", "ARI maks", ".3f"),
                   ("terklaster", "ARI terklaster median", ".3f"),
                   ("silang", "ARI median semua pasangan seed", ".3f")])
    u = s_k[s_k.uji == "A_msl128"].iloc[0]
    return L + ["", f"Sebagai patokan: ARI antar-seed di hasil utama sendiri mediannya {u.ari_median:.3f}, minimum "
                    f"{u.ari_min:.3f}.", ""]
