"""Preprocessing korpus kerja (pedoman kerja proyek bag. 6.3; proposal subbab 3.3). Masukan: kolom isi_model.

Pembersihan dasar (kedua versi): sambung tanda hubung akhir baris (tanda hubung dipertahankan, karena hampir selalu
kata ulang atau gabungan), buang URL/email, buang nomor temuan di awal teks, buang penanda daftar di awal baris
(a. b. 1) sehingga satu daftar menjadi satu kalimat), rapatkan spasi.

Unit teks:
  opsi1 = 150 kata pertama.
  opsi4 = 90 kata pertama + hingga 8 kalimat bersinyal sebab/akibat dari sisa teks (sinyal kuat didahulukan, lalu
          lemah; urutan asli dipertahankan; tiap kalimat dipotong 60 kata). Daftar: resources/sinyal_sebab_akibat.csv.
Dua versi:
  teks_embedding : hasil pembersihan dasar (huruf dan urutan kata tetap).
  teks_bow       : case folding; normalisasi istilah (resources/normalisasi.csv); angka dan nominal dibuang; kata
                   ulang digabung; tokenisasi; stopword Sastrawi + domain (resources/stopword_domain.txt); stemming
                   Sastrawi; lalu hanya token yang muncul di >= 3 LHP berbeda dalam korpus yang sama.
Keluaran: data/processed/teks/{korpus}_{opsi}.csv, vocab_{korpus}_{opsi}.txt (unigram+bigram tersaring),
          outputs/tables/ringkasan_preprocessing.csv
"""
import collections
import csv
import re
import sys
from pathlib import Path

import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

URL = re.compile(r"(?i)\b(?:https?://|www\.)\S+|\b[\w.+-]+@[\w-]+\.\w+(?:\.\w+)?|\b[\w-]+(?:\.[\w-]+)*\.(?:go|co|ac|or)\.id(?:/\S*)?")
NOMOR_AWAL = re.compile(r"^\s*(?:\d+(?:\.\d+)*\.?|[A-H](?:\.\d+)?[.\-]\s?\d*(?:\.\d+)*\.?)\s+")
PENANDA = re.compile(r"(?m)^\s*(?:\(?[a-z]\)|[a-z]\.|\(?\d{1,2}\)|\d{1,2}\.)\s+")
SINGKATAN = ["No", "no", "Rp", "s.d", "dkk", "dhi", "Tbk", "PT", "CV", "Dr", "dr", "Ir", "Drs", "Hlm", "hal", "Jl",
             "a.n", "u.p", "c.q", "Prov", "Kab", "St", "vs", "dll", "dst"]
ROMAWI = {"ii", "iii", "iv", "vi", "vii", "viii", "ix", "xi", "xii", "xiii"}


def bersih_dasar(s):
    s = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1-\2", s)
    s = URL.sub(" ", s)
    s = NOMOR_AWAL.sub("", s, count=1)
    s = PENANDA.sub("", s)
    s = s.replace("", " ").replace("•", " ")
    return re.sub(r"\s+", " ", s).strip()


def kalimat(s):
    for a in SINGKATAN:
        s = re.sub(rf"\b{re.escape(a)}\.", a.replace(".", "\u0001") + "\u0001", s)
    out = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9“\"(])", s)
    return [x.replace("\u0001", ".") for x in out if x.strip()]


def baca_sinyal():
    d = pd.read_csv(C.RESOURCES_DIR / "sinyal_sebab_akibat.csv", dtype=str)
    return {k: re.compile(r"(?i)\b(?:" + "|".join(d[d.kekuatan == k].kata) + r")\b") for k in ("kuat", "lemah")}


def unit_teks(s, opsi, sinyal):
    """Kembalikan (teks unit, jumlah kalimat sinyal yang dipakai)."""
    kata = s.split()
    if opsi == "opsi1":
        return " ".join(kata[:C.OPSI1_KATA]), 0
    awal = " ".join(kata[:C.OPSI4_KATA_AWAL])
    sisa = kalimat(" ".join(kata[C.OPSI4_KATA_AWAL:]))
    kuat = [i for i, k in enumerate(sisa) if sinyal["kuat"].search(k)]
    lemah = [i for i, k in enumerate(sisa) if i not in set(kuat) and sinyal["lemah"].search(k)]
    pilih = sorted((kuat + lemah)[:C.OPSI4_MAKS_KALIMAT])
    tambah = [" ".join(sisa[i].split()[:C.OPSI4_MAKS_KATA_PER_KALIMAT]) for i in pilih]
    return " ".join([awal] + tambah), len(pilih)


class Bow:
    def __init__(self):
        self.stem = StemmerFactory().create_stemmer()
        dom = {l.strip() for l in (C.RESOURCES_DIR / "stopword_domain.txt").read_text(encoding="utf-8").splitlines()
               if l.strip() and not l.startswith("#")}
        self.stop = set(StopWordRemoverFactory().get_stop_words()) | dom
        with open(C.RESOURCES_DIR / "normalisasi.csv", encoding="utf-8") as f:
            pasangan = [(r["pola"], r["ganti"]) for r in csv.DictReader(f)]
        pasangan.sort(key=lambda x: -len(x[0]))
        self.norm = [(re.compile(r"\b" + r"[\s\-]+".join(map(re.escape, p.split())) + r"\b"), g) for p, g in pasangan]
        self.lindung = {g for _, g in pasangan}
        self.cache = {}

    def kata_dasar(self, w):
        if w not in self.cache:
            self.cache[w] = w if (w in self.lindung or any(c.isdigit() for c in w) or len(w) <= 3) else self.stem.stem(w)
        return self.cache[w]

    def token(self, s):
        s = s.lower()
        s = re.sub(r"\brp\.?\s*[\d.,]+", " ", s)
        for pola, ganti in self.norm:
            s = pola.sub(ganti, s)
        s = re.sub(r"\be-([a-z]+)", r"e\1", s)                       # e-katalog -> ekatalog
        s = re.sub(r"\b([a-z]{3,})-(?:[a-z]*\1[a-z]*)\b", r"\1", s)   # masing-masing, kehati-hatian
        s = re.sub(r"\b([a-z]*?([a-z]{3,}))-\2[a-z]*\b", r"\1", s)
        out = []
        for w in re.findall(r"[a-z][a-z0-9]*", s):
            if len(w) < 2 or w in ROMAWI or w in self.stop:
                continue
            d = self.kata_dasar(w)
            if len(d) < 2 or d in self.stop:
                continue
            out.append(d)
        return out


def ngram(tok):
    return set(tok) | {f"{a} {b}" for a, b in zip(tok, tok[1:])}


def proses_korpus(nama, path, bow, sinyal, daftar_opsi=C.OPSI, keluar=None):
    """Tulis teks dan vocab satu korpus ke folder `keluar`; kembalikan baris ringkasan per opsi."""
    keluar = keluar or C.TEKS_DIR
    keluar.mkdir(parents=True, exist_ok=True)
    k = pd.read_csv(path, dtype=str, keep_default_na=False)
    dasar = [bersih_dasar(x) for x in k.isi_model]
    ringkas = []
    for opsi in daftar_opsi:
        unit = [unit_teks(x, opsi, sinyal) for x in dasar]
        emb = [u for u, _ in unit]
        tok = [bow.token(u) for u in emb]
        df_sumber = collections.defaultdict(set)
        for doc, t in zip(k.id_dokumen, tok):
            for g in ngram(t):
                df_sumber[g].add(doc)
        lolos = {g for g, s in df_sumber.items() if len(s) >= C.MIN_DOKUMEN_SUMBER}
        uni = {g for g in lolos if " " not in g}
        tok_f = [[w for w in t if w in uni] for t in tok]
        # vocab dihitung ulang pada token tersaring agar bigram mengikuti teks akhir
        df2 = collections.defaultdict(set)
        for doc, t in zip(k.id_dokumen, tok_f):
            for g in ngram(t):
                df2[g].add(doc)
        vocab = sorted(g for g, s in df2.items() if len(s) >= C.MIN_DOKUMEN_SUMBER)
        out = pd.DataFrame({"id_dokumen": k.id_dokumen, "urutan": k.urutan, "teks_embedding": emb,
                            "teks_bow": [" ".join(t) for t in tok_f]})
        assert (out.teks_embedding.str.len() > 0).all() and (out.teks_bow.str.len() > 0).all()
        out.to_csv(keluar / f"{nama}_{opsi}.csv", index=False, encoding="utf-8")
        (keluar / f"vocab_{nama}_{opsi}.txt").write_text("\n".join(vocab) + "\n", encoding="utf-8")
        nk = [len(e.split()) for e in emb]
        nb = [len(t) for t in tok_f]
        ringkas.append({"korpus": nama, "opsi": opsi, "dokumen": len(out), "lhp": k.id_dokumen.nunique(),
                        "kata_embedding_median": int(pd.Series(nk).median()), "kata_embedding_maks": max(nk),
                        "token_bow_median": int(pd.Series(nb).median()), "token_bow_min": min(nb),
                        "unigram_sebelum_saring": len({g for g in df_sumber if " " not in g}),
                        "unigram_sesudah_saring": sum(" " not in v for v in vocab),
                        "bigram_sesudah_saring": sum(" " in v for v in vocab),
                        "kalimat_sinyal_median": int(pd.Series([n for _, n in unit]).median())})
        print(ringkas[-1], flush=True)
    return ringkas


def main():
    sinyal = baca_sinyal()
    bow = Bow()
    ringkas = []
    for nama, path in C.KORPUS.items():
        ringkas += proses_korpus(nama, path, bow, sinyal)
    pd.DataFrame(ringkas).to_csv(C.TABLES_DIR / "ringkasan_preprocessing.csv", index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
