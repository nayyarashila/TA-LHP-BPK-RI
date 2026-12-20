"""Uji sensitivitas konfigurasi BERTopic terpilih (keputusan peneliti 01-12-2026). TANPA grid; 5 seed.

  python src/sensitivitas.py

  1. Reproduksi: konfigurasi terpilih pada korpus A (max_seq_length bawaan, 128) harus sama dengan penetapan grid.
  2. max_seq_length 256 dan 512 pada korpus A; ARI terhadap hasil 128 (seed sama, dan semua pasangan seed).
  3. Konfigurasi terpilih pada korpus AB, A tafsir A ketat, dan A tafsir B; ARI terhadap hasil korpus A pada butir
     yang sama (seed sama).
Keluaran angka: outputs/tables/sensitivitas_run.csv, sensitivitas_konfigurasi.csv, sensitivitas_banding.csv.
Penetapan topik: outputs/models/sensitivitas_assign.csv.
"""
import hashlib
import itertools
import json
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # model sudah ada di cache; gagal lebih baik daripada diam-diam berbeda

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from metrik import muat_teks, referensi_penuh, stabilitas, ukur  # noqa: E402
from model_bertopic import embedding, satu_run  # noqa: E402
from preprocess import Bow, baca_sinyal, proses_korpus  # noqa: E402

OPSI, NN, MCS = C.PILIHAN["opsi"], C.PILIHAN["n_neighbors"], C.PILIHAN["min_cluster_size"]


def embedding_msl(teks, msl, model_cache):
    """Embedding korpus A dengan max_seq_length lain; cache terpisah, dicek hash."""
    p = C.MODELS_DIR / f"emb_A_{OPSI}_msl{msl}.npy"
    meta = p.with_suffix(".json")
    h = hashlib.sha256((f"{C.EMBEDDING_MODEL}\n{msl}\n" + "\n".join(teks)).encode("utf-8")).hexdigest()
    if p.exists() and meta.exists() and json.loads(meta.read_text())["hash"] == h:
        return np.load(p), json.loads(meta.read_text())
    if "m" not in model_cache:
        from sentence_transformers import SentenceTransformer
        model_cache["m"] = SentenceTransformer(C.EMBEDDING_MODEL, device="cpu")
    m = model_cache["m"]
    assert msl <= m[0].auto_model.config.max_position_embeddings, "melebihi batas posisi model"
    bawaan = m.max_seq_length
    m.max_seq_length = msl
    n_tok = [len(x) for x in m.tokenizer(list(teks), truncation=False)["input_ids"]]
    e = m.encode(list(teks), batch_size=32, show_progress_bar=False, convert_to_numpy=True)
    m.max_seq_length = bawaan
    np.save(p, e)
    info = {"hash": h, "max_seq_length": msl, "token_median": int(np.median(n_tok)), "token_maks": int(max(n_tok)),
            "prop_terpotong": float(np.mean([n > msl for n in n_tok])), "dimensi": int(e.shape[1])}
    meta.write_text(json.dumps(info))
    return e, info


def lima_seed(nama, d, vocab, e, info, ref_penuh, runs, konfig, assign):
    ref_opsi = [set(x.split()) for x in d.teks_bow]
    per_seed = {}
    for seed in C.SEEDS:
        label, kata, _ = satu_run(d.teks_bow.tolist(), vocab, e, NN, MCS, seed)
        per_seed[seed] = label
        runs.append({"uji": nama, "seed": seed, **ukur(label, kata, d.id_dokumen, ref_opsi, ref_penuh)})
        assign += [{"uji": nama, "seed": seed, "id_dokumen": a, "urutan": b, "topik": int(c)}
                   for a, b, c in zip(d.id_dokumen, d.urutan, label)]
    r = pd.DataFrame(runs[-len(C.SEEDS):])
    med = r.drop(columns=["uji", "seed", "ukuran_topik"]).median(numeric_only=True).to_dict()
    konfig.append({"uji": nama, "butir": len(d), "lhp": d.id_dokumen.nunique(),
                   "max_seq_length": info["max_seq_length"], "prop_terpotong": info["prop_terpotong"], **med,
                   "n_topik_min": int(r.n_topik.min()), "n_topik_maks": int(r.n_topik.max()),
                   **stabilitas(list(per_seed.values()))})
    k = konfig[-1]
    print(f"{nama:18} | butir {len(d)} topik {k['n_topik']:.0f} ({k['n_topik_min']}-{k['n_topik_maks']}) "
          f"outlier {k['prop_outlier']:.2f} ARI antar-seed {k['ari_median']:.2f}", flush=True)
    return per_seed


def main():
    warnings.filterwarnings("ignore")
    cache, runs, konfig, assign, banding = {}, [], [], [], []

    # 1. rujukan: korpus A, 128 token
    d, vocab = muat_teks("A", OPSI)
    e, info = embedding("A", OPSI, d.teks_embedding.tolist(), cache)
    assert info["max_seq_length"] == 128
    utama = lima_seed("A_msl128", d, vocab, e, info, referensi_penuh("A"), runs, konfig, assign)
    grid = pd.read_csv(C.MODELS_DIR / "bertopic_assign_A.csv", dtype={"urutan": str})
    grid = grid[(grid.opsi == OPSI) & (grid.n_neighbors == NN) & (grid.min_cluster_size == MCS)]
    for seed, label in utama.items():
        g = grid[grid.seed == seed]
        assert list(zip(g.id_dokumen, g.urutan)) == list(zip(d.id_dokumen, d.urutan))
        assert np.array_equal(g.topik.to_numpy(), label), f"tidak mereproduksi grid pada seed {seed}"
    print("reproduksi grid: 5/5 seed sama persis", flush=True)

    # 2. max_seq_length lain
    for msl in C.SENS_MAX_SEQ_LENGTH:
        em, im = embedding_msl(d.teks_embedding.tolist(), msl, cache)
        nama = f"A_msl{msl}"
        hasil = lima_seed(nama, d, vocab, em, im, referensi_penuh("A"), runs, konfig, assign)
        for seed in C.SEEDS:
            a, b = utama[seed], hasil[seed]
            m = (a >= 0) & (b >= 0)
            banding.append({"uji": nama, "seed": seed, "butir_sama": len(a),
                            "ari": adjusted_rand_score(a, b), "ari_terklaster": adjusted_rand_score(a[m], b[m]),
                            "butir_terklaster_keduanya": int(m.sum()), "topik_128": len(set(a[a >= 0])),
                            "topik_uji": len(set(b[b >= 0])),
                            "ari_median_semua_pasangan_seed": float(np.median(
                                [adjusted_rand_score(utama[x], hasil[y])
                                 for x, y in itertools.product(C.SEEDS, C.SEEDS)]))})

    # 3. korpus lain
    sinyal, bow = baca_sinyal(), Bow()
    for nama, path in C.KORPUS_SENS.items():
        proses_korpus(nama, path, bow, sinyal, daftar_opsi=(OPSI,))
    kunci_a = list(zip(d.id_dokumen, d.urutan))
    for korpus in ("AB",) + tuple(C.KORPUS_SENS):
        dk, vk = muat_teks(korpus, OPSI)
        ek, ik = embedding(korpus, OPSI, dk.teks_embedding.tolist(), cache)
        assert ik["max_seq_length"] == 128
        hasil = lima_seed(korpus, dk, vk, ek, ik, referensi_penuh(korpus), runs, konfig, assign)
        posisi = {k: i for i, k in enumerate(zip(dk.id_dokumen, dk.urutan))}
        sama = [(i, posisi[k]) for i, k in enumerate(kunci_a) if k in posisi]
        ia, ik_ = (np.array(x) for x in zip(*sama))
        for seed in C.SEEDS:
            a, b = utama[seed][ia], hasil[seed][ik_]
            m = (a >= 0) & (b >= 0)
            banding.append({"uji": korpus, "seed": seed, "butir_sama": len(sama),
                            "ari": adjusted_rand_score(a, b), "ari_terklaster": adjusted_rand_score(a[m], b[m]),
                            "butir_terklaster_keduanya": int(m.sum()), "topik_128": len(set(utama[seed]) - {-1}),
                            "topik_uji": len(set(hasil[seed]) - {-1}),
                            "ari_median_semua_pasangan_seed": float(np.median(
                                [adjusted_rand_score(utama[x][ia], hasil[y][ik_])
                                 for x, y in itertools.product(C.SEEDS, C.SEEDS)]))})

    for nama, isi in [("sensitivitas_run", runs), ("sensitivitas_konfigurasi", konfig),
                      ("sensitivitas_banding", banding)]:
        pd.DataFrame(isi).to_csv(C.TABLES_DIR / f"{nama}.csv", index=False, encoding="utf-8")
    pd.DataFrame(assign).to_csv(C.MODELS_DIR / "sensitivitas_assign.csv", index=False, encoding="utf-8")
    print(pd.DataFrame(banding).to_string(index=False))


if __name__ == "__main__":
    main()
