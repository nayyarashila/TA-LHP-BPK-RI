"""BERTopic (pedoman kerja proyek bag. 6.4 dan 6.7; Tabel 3.1 proposal) + grid min_cluster_size x n_neighbors x 5 seed.

  python src/model_bertopic.py --korpus A          -> grid penuh (termasuk konfigurasi Tabel 3.1)
  python src/model_bertopic.py --korpus AB --hanya-tabel31

Embedding teks_embedding disimpan di outputs/models/emb_*.npy (dibuat ulang bila teks berubah, dicek hash).
Dokumen yang diberikan ke c-TF-IDF = teks_bow, vocabulary = unigram+bigram yang muncul di >= 3 LHP.
Keluaran angka: outputs/tables/bertopic_run_{korpus}.csv (tiap run), bertopic_konfigurasi_{korpus}.csv (median 5 seed
+ stabilitas), embedding_{korpus}.json. Penetapan topik per dokumen dan kata kunci: outputs/models/ (bukan laporan;
jangan dibuka sebelum validasi peneliti selesai).
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from metrik import muat_teks, referensi_penuh, stabilitas, ukur  # noqa: E402


def embedding(korpus, opsi, teks, model_cache):
    C.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    p = C.MODELS_DIR / f"emb_{korpus}_{opsi}.npy"
    h = hashlib.sha256((C.EMBEDDING_MODEL + "\n" + "\n".join(teks)).encode("utf-8")).hexdigest()
    meta = p.with_suffix(".json")
    if p.exists() and meta.exists() and json.loads(meta.read_text())["hash"] == h:
        return np.load(p), json.loads(meta.read_text())
    if "m" not in model_cache:
        from sentence_transformers import SentenceTransformer
        model_cache["m"] = SentenceTransformer(C.EMBEDDING_MODEL, device="cpu")
    m = model_cache["m"]
    n_tok = [len(x) for x in m.tokenizer(list(teks), truncation=False)["input_ids"]]
    e = m.encode(list(teks), batch_size=32, show_progress_bar=False, convert_to_numpy=True)
    np.save(p, e)
    info = {"hash": h, "max_seq_length": int(m.max_seq_length), "token_median": int(np.median(n_tok)),
            "token_maks": int(max(n_tok)), "prop_terpotong": float(np.mean([n > m.max_seq_length for n in n_tok])),
            "dimensi": int(e.shape[1])}
    meta.write_text(json.dumps(info))
    return e, info


def satu_run(teks_bow, vocab, emb, nn, mcs, seed):
    from bertopic import BERTopic
    from hdbscan import HDBSCAN
    from sklearn.feature_extraction.text import CountVectorizer
    from umap import UMAP
    tm = BERTopic(
        umap_model=UMAP(n_neighbors=nn, n_components=C.TABEL31["n_components"], min_dist=C.TABEL31["min_dist"],
                        metric="cosine", random_state=seed),
        hdbscan_model=HDBSCAN(min_cluster_size=mcs, metric="euclidean", cluster_selection_method="eom",
                              prediction_data=True),
        vectorizer_model=CountVectorizer(ngram_range=C.NGRAM, tokenizer=str.split, token_pattern=None,
                                         lowercase=False, vocabulary=vocab),
        top_n_words=C.TOP_N_KATA, calculate_probabilities=False, verbose=False)
    label, _ = tm.fit_transform(teks_bow, emb)
    label = np.asarray(label)
    fitur = np.asarray(tm.vectorizer_model.get_feature_names_out())
    uni = np.array([" " not in f for f in fitur])
    kata, kata_ng = [], []
    for baris, t in enumerate(sorted(set(label.tolist()))):
        if t == -1:
            continue
        w = tm.c_tf_idf_[baris].toarray().ravel()
        urut = np.argsort(-w, kind="stable")
        kata.append([fitur[i] for i in urut if uni[i] and w[i] > 0][:C.TOP_N_KATA])
        kata_ng.append([fitur[i] for i in urut if w[i] > 0][:C.TOP_N_KATA])
    return label, kata, kata_ng


def main(korpus, hanya31):
    import warnings
    warnings.filterwarnings("ignore")
    ref_penuh = referensi_penuh(korpus)
    cache, runs, konfig, assign, kata_rows, info_emb, embs = {}, [], [], [], [], {}, {}
    nns = (C.TABEL31["n_neighbors"],) if hanya31 else C.GRID_N_NEIGHBORS
    mcss = (C.TABEL31["min_cluster_size"],) if hanya31 else C.GRID_MIN_CLUSTER_SIZE
    for opsi in C.OPSI:
        d, vocab = muat_teks(korpus, opsi)
        e, info = embedding(korpus, opsi, d.teks_embedding.tolist(), cache)
        info_emb[opsi], embs[opsi] = info, e
        ref_opsi = [set(x.split()) for x in d.teks_bow]
        for nn in nns:
            for mcs in mcss:
                t0 = time.time()
                per_seed = []
                for seed in C.SEEDS:
                    label, kata, kata_ng = satu_run(d.teks_bow.tolist(), vocab, e, nn, mcs, seed)
                    per_seed.append(label)
                    runs.append({"korpus": korpus, "opsi": opsi, "n_neighbors": nn, "min_cluster_size": mcs,
                                 "seed": seed, **ukur(label, kata, d.id_dokumen, ref_opsi, ref_penuh)})
                    assign += [{"opsi": opsi, "n_neighbors": nn, "min_cluster_size": mcs, "seed": seed,
                                "id_dokumen": a, "urutan": b, "topik": int(c)}
                               for a, b, c in zip(d.id_dokumen, d.urutan, label)]
                    kata_rows += [{"opsi": opsi, "n_neighbors": nn, "min_cluster_size": mcs, "seed": seed, "topik": i,
                                   "unigram": " | ".join(u), "ngram": " | ".join(g)}
                                  for i, (u, g) in enumerate(zip(kata, kata_ng))]
                r = pd.DataFrame(runs[-len(C.SEEDS):])
                med = r.drop(columns=["korpus", "opsi", "seed", "ukuran_topik"]).median(numeric_only=True).to_dict()
                konfig.append({"korpus": korpus, "opsi": opsi, "n_neighbors": nn, "min_cluster_size": mcs,
                               **{k: v for k, v in med.items() if k not in ("n_neighbors", "min_cluster_size")},
                               "n_topik_min": int(r.n_topik.min()), "n_topik_maks": int(r.n_topik.max()),
                               **stabilitas(per_seed)})
                k = konfig[-1]
                print(f"{korpus} {opsi} nn={nn:2} mcs={mcs:2} | topik {k['n_topik']:.0f} outlier {k['prop_outlier']:.2f} "
                      f"ARI {k['ari_median']:.2f} | {time.time() - t0:.0f}s", flush=True)
    # kemiripan embedding opsi1 vs opsi4
    a, b = embs[C.OPSI[0]], embs[C.OPSI[1]]
    cos = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
    info_emb["cosine_opsi1_vs_opsi4"] = {"median": float(np.median(cos)), "min": float(cos.min()),
                                         "prop_ge_0.99": float((cos >= 0.99).mean())}
    akhiran = f"{korpus}_tabel31" if hanya31 else korpus
    C.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(runs).to_csv(C.TABLES_DIR / f"bertopic_run_{akhiran}.csv", index=False, encoding="utf-8")
    pd.DataFrame(konfig).to_csv(C.TABLES_DIR / f"bertopic_konfigurasi_{akhiran}.csv", index=False, encoding="utf-8")
    (C.TABLES_DIR / f"embedding_{korpus}.json").write_text(json.dumps(info_emb, indent=1), encoding="utf-8")
    pd.DataFrame(assign).to_csv(C.MODELS_DIR / f"bertopic_assign_{akhiran}.csv", index=False, encoding="utf-8")
    pd.DataFrame(kata_rows).to_csv(C.MODELS_DIR / f"bertopic_kata_{akhiran}.csv", index=False, encoding="utf-8")
    print("selesai", akhiran)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--korpus", choices=list(C.KORPUS), default="A")
    ap.add_argument("--hanya-tabel31", action="store_true")
    a = ap.parse_args()
    main(a.korpus, a.hanya_tabel31)
