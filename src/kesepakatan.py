"""Ukuran kesepakatan antar-penilai: persen sepakat, Cohen kappa, dan selang kepercayaan bootstrap."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402


def di_korpus_a(kat):
    return kat in {"kuat", "borderline_bisa_dipakai"}


def kesepakatan(a, b, bobot=None, n_boot=2000):
    """Persen sepakat + Cohen kappa (opsional berbobot linear untuk urutan label) + CI bootstrap 95% (seed 42)."""
    import numpy as np
    from sklearn.metrics import cohen_kappa_score
    a, b = np.array(a, dtype=object), np.array(b, dtype=object)
    labels = bobot or sorted(set(a) | set(b))

    def k(x, y):
        if len(set(x) | set(y)) < 2:
            return float("nan")
        return float(cohen_kappa_score(list(x), list(y), labels=labels, weights="linear" if bobot else None))
    rng = np.random.default_rng(C.SEED)
    ks, ps = [], []
    for _ in range(n_boot):
        i = rng.integers(0, len(a), len(a))
        ps.append(float((a[i] == b[i]).mean()))
        v = k(a[i], b[i])
        if v == v:
            ks.append(v)
    q = lambda v: [round(float(x), 3) for x in np.percentile(v, [2.5, 97.5])] if v else None  # noqa: E731
    return {"n": len(a), "sepakat": int((a == b).sum()), "persen": round(float((a == b).mean()) * 100, 1),
            "persen_ci": q([x * 100 for x in ps]), "kappa": round(k(a, b), 3), "kappa_ci": q(ks)}
