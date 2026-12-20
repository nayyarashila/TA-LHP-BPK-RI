"""Metrik bersama untuk BERTopic, LDA, dan NMF (pedoman kerja proyek bag. 6.6). Hanya angka; tidak mencetak kata atau teks."""
import collections
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402


def muat_teks(korpus, opsi):
    d = pd.read_csv(C.TEKS_DIR / f"{korpus}_{opsi}.csv", dtype=str, keep_default_na=False)
    vocab = [x for x in (C.TEKS_DIR / f"vocab_{korpus}_{opsi}.txt").read_text(encoding="utf-8").split("\n") if x]
    return d, vocab


def referensi_penuh(korpus):
    """Teks BoW isi_model PENUH (tanpa saringan df) sebagai korpus rujukan NPMI yang sama untuk opsi1 dan opsi4."""
    p = C.TEKS_DIR / f"{korpus}_penuh_bow.csv"
    if not p.exists():
        from preprocess import Bow, bersih_dasar
        k = pd.read_csv({**C.KORPUS, **C.KORPUS_SENS}[korpus], dtype=str, keep_default_na=False)
        b = Bow()
        pd.DataFrame({"id_dokumen": k.id_dokumen, "urutan": k.urutan,
                      "teks_bow": [" ".join(b.token(bersih_dasar(x))) for x in k.isi_model]}).to_csv(
            p, index=False, encoding="utf-8")
    return [set(x.split()) for x in pd.read_csv(p, dtype=str, keep_default_na=False).teks_bow]


def npmi(topik_kata, dokumen):
    """Rata-rata NPMI pasangan top-N kata per topik, ko-okurensi tingkat dokumen; pasangan tak pernah bersama = -1."""
    n = len(dokumen)
    perlu = {w for t in topik_kata for w in t}
    letak = collections.defaultdict(set)
    for i, d in enumerate(dokumen):
        for w in perlu & d:
            letak[w].add(i)
    skor = []
    for t in topik_kata:
        s = []
        for a, b in itertools.combinations(t, 2):
            bersama = len(letak[a] & letak[b])
            if bersama == 0:
                s.append(-1.0)
            elif bersama == n:
                s.append(1.0)
            else:
                pab = bersama / n
                s.append(math.log(pab / (len(letak[a]) / n * len(letak[b]) / n)) / -math.log(pab))
        if s:
            skor.append(sum(s) / len(s))
    return float(np.mean(skor)) if skor else float("nan")


def ukur(label, topik_kata, sumber, ref_opsi, ref_penuh):
    """label: topik tiap dokumen (-1 = outlier). topik_kata: list top-N unigram per topik."""
    label = np.asarray(label)
    n = len(label)
    sumber = np.asarray(sumber)
    ids = sorted(set(label.tolist()) - {-1})
    ukuran, dominan, dok_dominan, layak = [], 0, 0, 0
    for t in ids:
        m = label == t
        s = int(m.sum())
        ukuran.append(s)
        porsi = collections.Counter(sumber[m].tolist()).most_common(1)[0][1] / s
        if porsi > 0.5:
            dominan += 1
            dok_dominan += s
        elif s >= C.SARAN_MIN_UKURAN_TOPIK:
            layak += 1
    kata = [t for t in topik_kata if t]
    return {"n_topik": len(ids), "prop_outlier": float((label == -1).mean()),
            "prop_topik_terbesar": max(ukuran) / n if ukuran else 1.0,
            "ukuran_topik": " ".join(map(str, sorted(ukuran, reverse=True))),
            "n_topik_dominan_1lhp": dominan, "prop_topik_dominan_1lhp": dominan / len(ids) if ids else 1.0,
            "prop_dok_di_topik_dominan": dok_dominan / n, "n_topik_layak": layak,
            "npmi_opsi": npmi(kata, ref_opsi), "npmi_penuh": npmi(kata, ref_penuh),
            "diversity": len({w for t in kata for w in t}) / sum(len(t) for t in kata) if kata else float("nan")}


def stabilitas(label_per_seed):
    """ARI antar semua pasangan seed (semua dokumen; dan hanya dokumen yang terklaster di keduanya) serta persistensi
    topik: untuk tiap topik di satu seed, Jaccard terbaik terhadap topik di seed lain (semua pasangan berurutan)."""
    from sklearn.metrics import adjusted_rand_score
    L = [np.asarray(x) for x in label_per_seed]
    ari, ari_k, jac = [], [], []
    for a, b in itertools.combinations(L, 2):
        ari.append(adjusted_rand_score(a, b))
        m = (a >= 0) & (b >= 0)
        if m.sum() > 1:
            ari_k.append(adjusted_rand_score(a[m], b[m]))
    for a, b in itertools.permutations(L, 2):
        tb = [set(np.flatnonzero(b == t)) for t in set(b.tolist()) - {-1}]
        for t in set(a.tolist()) - {-1}:
            s = set(np.flatnonzero(a == t))
            jac.append(max((len(s & x) / len(s | x) for x in tb), default=0.0))
    return {"ari_median": float(np.median(ari)), "ari_min": float(min(ari)),
            "ari_terklaster_median": float(np.median(ari_k)) if ari_k else float("nan"),
            "jaccard_rerata": float(np.mean(jac)) if jac else 0.0,
            "prop_topik_persisten_j05": float(np.mean([j >= 0.5 for j in jac])) if jac else 0.0}
