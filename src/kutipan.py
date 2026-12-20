"""Pencocokan kutipan label terhadap isi butir. Dipakai src/isi_model.py.

Normalisasi: NFKC, huruf kecil, tanda kutip/tanda pisah diseragamkan, penyambung baris "-\\n" dua varian, spasi
dirapatkan. Status: OK | OK_SPASI (cocok hanya bila semua spasi dibuang: kata menempel/terputus akibat ekstraksi)
| GAGAL. Kutipan dengan " ... " dicek per potongan, berurutan.
"""
import re
import unicodedata

KOSONG = {"", "-", "TIDAK_DAPAT_DIVERIFIKASI"}


def _dasar(s):
    s = unicodedata.normalize("NFKC", s).lower()
    for a, b in [("‘", "'"), ("’", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-"),
                 ("­", ""), ("", " ")]:
        s = s.replace(a, b)
    return s


def varian(s):
    """Dua varian penyambung baris: 'kehati-\\nhatian' -> 'kehati-hatian' dan 'kehatihatian'."""
    s = _dasar(s)
    v1 = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "-", s)).strip()
    v2 = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", s)).strip()
    return v1, v2


def cocok(kutipan, isi_var):
    """Kembalikan OK / OK_SPASI / GAGAL untuk kutipan (dengan ' ... ') terhadap isi."""
    potong = [p.strip(" .\"'") for p in re.split(r"\s*(?:\.\.\.|…)\s*", kutipan) if p.strip(" .\"'")]
    if not potong:
        return "GAGAL"
    for mode, label in (("spasi", "OK"), ("tanpa_spasi", "OK_SPASI")):
        for teks in isi_var:
            T = teks if mode == "spasi" else teks.replace(" ", "")
            pos, ok = 0, True
            for p in potong:
                q = re.sub(r"\s+", " ", _dasar(p)).strip()
                q = q if mode == "spasi" else q.replace(" ", "")
                i = T.find(q, pos)
                if i < 0:
                    ok = False
                    break
                pos = i + len(q)
            if ok:
                return label
    return "GAGAL"
