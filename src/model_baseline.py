"""Model pembanding (pedoman kerja proyek bag. 6.5): LDA (Gensim, passes 20) dan NMF (TF-IDF, init nndsvd) pada teks_bow,
K = 4..12, seluruh grid dilaporkan. LDA diulang untuk 5 seed (stabilitas); NMF dengan nndsvd deterministik sehingga
dijalankan sekali (seed 42). Topik dokumen = bobot topik terbesar.
Keluaran: outputs/tables/pembanding_run_{korpus}.csv dan pembanding_konfigurasi_{korpus}.csv; penetapan dan kata
kunci di outputs/models/ (jangan dibuka sebelum validasi selesai).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from metrik import muat_teks, referensi_penuh, stabilitas, ukur  # noqa: E402


def lda(token, k, seed):
    from gensim.corpora import Dictionary
    from gensim.models import LdaModel
    kamus = Dictionary(token)
    korpus = [kamus.doc2bow(t) for t in token]
    m = LdaModel(corpus=korpus, id2word=kamus, num_topics=k, passes=C.LDA_PASSES, random_state=seed)
    label = [max(m.get_document_topics(b, minimum_probability=0.0), key=lambda x: x[1])[0] for b in korpus]
    kata = [[w for w, _ in m.show_topic(i, topn=C.TOP_N_KATA)] for i in range(k)]
    return np.asarray(label), kata


def nmf(teks, k, seed):
    from sklearn.decomposition import NMF
    from sklearn.feature_extraction.text import TfidfVectorizer
    v = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False)
    X = v.fit_transform(teks)
    m = NMF(n_components=k, init="nndsvd", random_state=seed, max_iter=1000)
    W = m.fit_transform(X)
    f = v.get_feature_names_out()
    kata = [[f[i] for i in np.argsort(-h, kind="stable")[:C.TOP_N_KATA] if h[i] > 0] for h in m.components_]
    return W.argmax(1), kata


def main(korpus):
    ref_penuh = referensi_penuh(korpus)
    runs, konfig, assign, kata_rows = [], [], [], []
    for opsi in C.OPSI:
        d, _ = muat_teks(korpus, opsi)
        token = [x.split() for x in d.teks_bow]
        ref_opsi = [set(x) for x in token]
        for model, seeds in (("LDA", C.SEEDS), ("NMF", (C.SEED,))):
            for k in C.GRID_K:
                per_seed = []
                for seed in seeds:
                    label, kata = lda(token, k, seed) if model == "LDA" else nmf(d.teks_bow, k, seed)
                    per_seed.append(label)
                    runs.append({"korpus": korpus, "opsi": opsi, "model": model, "K": k, "seed": seed,
                                 **ukur(label, kata, d.id_dokumen, ref_opsi, ref_penuh)})
                    assign += [{"opsi": opsi, "model": model, "K": k, "seed": seed, "id_dokumen": a, "urutan": b,
                                "topik": int(c)} for a, b, c in zip(d.id_dokumen, d.urutan, label)]
                    kata_rows += [{"opsi": opsi, "model": model, "K": k, "seed": seed, "topik": i,
                                   "unigram": " | ".join(w)} for i, w in enumerate(kata)]
                r = pd.DataFrame(runs[-len(seeds):])
                med = r.drop(columns=["korpus", "opsi", "model", "seed", "ukuran_topik", "K"]).median(numeric_only=True)
                st = stabilitas(per_seed) if len(seeds) > 1 else {}
                konfig.append({"korpus": korpus, "opsi": opsi, "model": model, "K": k, "n_seed": len(seeds),
                               **med.to_dict(), **st})
                print(f"{korpus} {opsi} {model} K={k:2} | npmi {konfig[-1]['npmi_opsi']:.3f}", flush=True)
    pd.DataFrame(runs).to_csv(C.TABLES_DIR / f"pembanding_run_{korpus}.csv", index=False, encoding="utf-8")
    pd.DataFrame(konfig).to_csv(C.TABLES_DIR / f"pembanding_konfigurasi_{korpus}.csv", index=False, encoding="utf-8")
    C.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(assign).to_csv(C.MODELS_DIR / f"pembanding_assign_{korpus}.csv", index=False, encoding="utf-8")
    pd.DataFrame(kata_rows).to_csv(C.MODELS_DIR / f"pembanding_kata_{korpus}.csv", index=False, encoding="utf-8")
    print("selesai", korpus)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--korpus", choices=list(C.KORPUS), default="A")
    main(ap.parse_args().korpus)
