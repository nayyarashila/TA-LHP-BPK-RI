"""Bahan interpretasi topik (pedoman kerja proyek bag. 6.8) dari run rujukan konfigurasi terpilih.

  python src/bahan_interpretasi.py

Sumber: penetapan dan kata c-TF-IDF run seed rujukan pada grid korpus A (outputs/models/), embedding yang sama, dan
teks asli (kolom `isi` temuan.csv). Kolom interpretasi DIKOSONGKAN untuk peneliti; skrip ini tidak memberi label,
kategori, atau pemetaan COBIT. "Butir teratas" = cosine tertinggi terhadap centroid embedding anggota topik.
Tidak menimpa berkas yang sudah ada (bisa sudah berisi tulisan peneliti).
Keluaran: outputs/tables/bahan_interpretasi.xlsx, rujukan_penetapan_seed42.csv
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
from preprocess import ROMAWI, Bow  # noqa: E402

XLSX = C.TABLES_DIR / "bahan_interpretasi.xlsx"
RUJUKAN = C.TABLES_DIR / f"rujukan_penetapan_seed{C.SEED_RUJUKAN}.csv"
BATAS_SEL = 32000
KOLOM_PENELITI = ["label_topik", "alasan_label", "kategori", "domain_cobit", "proses_cobit", "ambigu_ke_domain",
                  "catatan"]
N_TERATAS = 5
KOLOM_BENTUK = "bentuk_kata_tersering_di_topik"


def pilih(df, konf):
    return df[(df.opsi == konf["opsi"]) & (df.n_neighbors == konf["n_neighbors"])
              & (df.min_cluster_size == konf["min_cluster_size"]) & (df.seed == C.SEED_RUJUKAN)]


def potong(s):
    """Pecah teks panjang menjadi bagian <= BATAS_SEL karakter, diutamakan di batas baris; tidak ada yang dibuang."""
    out = []
    while len(s) > BATAS_SEL:
        i = s.rfind("\n", 0, BATAS_SEL) + 1
        i = i if i > BATAS_SEL // 2 else BATAS_SEL
        out.append(s[:i])
        s = s[i:]
    return out + [s]


def tulis(ws, baris, lebar, isian=()):
    for r in baris:
        ws.append(r)
        for sel in ws[ws.max_row]:
            if isinstance(sel.value, str):
                sel.data_type = "s"  # teks yang diawali "=" tidak boleh menjadi rumus
            sel.alignment = Alignment(wrap_text=True, vertical="top")
    for sel in ws[1]:
        sel.font = Font(bold=True)
        if sel.value in isian:
            sel.fill = PatternFill("solid", fgColor="FFF2CC")
    for i, w in enumerate(lebar):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    ws.freeze_panes = "B2"


def bentuk_token(s, bow):
    """Untuk satu teks: {kata di teks_bow: Counter bentuk utuh}. Langkahnya sama dengan preprocess.Bow.token.
    Istilah hasil normalisasi (mis. "ti") dihitung dari frasa aslinya ("teknologi informasi" atau "ti")."""
    s = re.sub(r"\brp\.?\s*[\d.,]+", " ", s.lower())
    frasa = collections.defaultdict(collections.Counter)
    for pola, ganti in bow.norm:
        frasa[ganti].update(" ".join(m.group(0).split()) for m in pola.finditer(s))
        s = pola.sub(ganti, s)
    s = re.sub(r"\be-([a-z]+)", r"e\1", s)
    s = re.sub(r"\b([a-z]{3,})-(?:[a-z]*\1[a-z]*)\b", r"\1", s)
    s = re.sub(r"\b([a-z]*?([a-z]{3,}))-\2[a-z]*\b", r"\1", s)
    out = collections.defaultdict(collections.Counter)
    for w in re.findall(r"[a-z][a-z0-9]*", s):
        if len(w) < 2 or w in ROMAWI or w in bow.stop:
            continue
        d = bow.kata_dasar(w)
        if len(d) >= 2 and d not in bow.stop:
            out[d][w] += 1
    for ganti, asal in frasa.items():
        if ganti in out and asal:
            # yang tertulis langsung sebagai bentuk baku = total dikurangi yang berasal dari penggantian frasa
            langsung = out[ganti][ganti] - sum(asal.values())
            out[ganti] = asal + collections.Counter({ganti: max(langsung, 0)})
    return out


def tambah_bentuk(path):
    """Sisipkan kolom bentuk kata utuh di sheet ringkasan, sesudah 10_kata_teratas. Isi lain tidak diubah.
    Bentuk utuh = yang paling sering muncul pada unit teks butir ANGGOTA topik itu (seri: urutan abjad)."""
    wb = load_workbook(path)
    ws = wb["ringkasan"]
    kepala = [c.value for c in ws[1]]
    if KOLOM_BENTUK in kepala:
        sys.exit(f"kolom {KOLOM_BENTUK} sudah ada di {Path(path).name}; tidak diubah.")
    opsi = C.PILIHAN["opsi"]
    teks = pd.read_csv(C.TEKS_DIR / f"A_{opsi}.csv", dtype=str, keep_default_na=False)
    vocab = set((C.TEKS_DIR / f"vocab_A_{opsi}.txt").read_text(encoding="utf-8").split("\n"))
    a = pilih(pd.read_csv(C.MODELS_DIR / "bertopic_assign_A.csv", dtype={"urutan": str}), C.PILIHAN)
    a = a.merge(teks, on=["id_dokumen", "urutan"], validate="1:1")
    assert len(a) == len(teks)
    bow = Bow()
    per_topik = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in a.itertuples():
        bentuk = bentuk_token(r.teks_embedding, bow)
        # cocokkan dengan teks_bow yang dipakai model, agar bentuk kata berasal dari token yang sama persis
        hitung = collections.Counter({d: sum(c.values()) for d, c in bentuk.items() if d in vocab})
        assert hitung == collections.Counter(r.teks_bow.split()), f"token beda: {r.id_dokumen} u{r.urutan}"
        for d, c in bentuk.items():
            per_topik[r.topik][d].update(c)

    j_kata, j_id = kepala.index("10_kata_teratas") + 1, kepala.index("id_topik") + 1
    baru = j_kata + 1
    lebar = [ws.column_dimensions[get_column_letter(i)].width for i in range(1, len(kepala) + 1)]
    ws.insert_cols(baru)
    for i, w in enumerate(lebar[:j_kata] + [70] + lebar[j_kata:], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.cell(1, baru, KOLOM_BENTUK).font = Font(bold=True)
    ws.cell(1, baru).alignment = Alignment(wrap_text=True, vertical="top")
    for b in range(2, ws.max_row + 1):
        topik = int(ws.cell(b, j_id).value)
        isi = []
        for d in (x.strip() for x in ws.cell(b, j_kata).value.split(",")):
            c = per_topik[topik][d]
            assert c, f"kata {d!r} tidak ditemukan pada anggota topik {topik}"
            isi.append(f"{d} ({min(c, key=lambda w: (-c[w], w))})")
        ws.cell(b, baru, ", ".join(isi)).alignment = Alignment(wrap_text=True, vertical="top")
        print(f"  topik {topik}: {', '.join(isi)}")
    wb.save(path)
    print(f"kolom {KOLOM_BENTUK} ditambahkan ke {Path(path).name}")


def main():
    if XLSX.exists():
        sys.exit(f"{XLSX.name} sudah ada dan tidak ditimpa. Ganti nama berkas lama atau ubah XLSX ke nama berversi.")
    assign = pd.read_csv(C.MODELS_DIR / "bertopic_assign_A.csv", dtype={"urutan": str})
    kata = pd.read_csv(C.MODELS_DIR / "bertopic_kata_A.csv")
    a = pilih(assign, C.PILIHAN).reset_index(drop=True)
    kata = pilih(kata, C.PILIHAN).set_index("topik")
    teks = pd.read_csv(C.TEKS_DIR / f"A_{C.PILIHAN['opsi']}.csv", dtype=str, keep_default_na=False)
    e = np.load(C.MODELS_DIR / f"emb_A_{C.PILIHAN['opsi']}.npy")
    assert list(zip(a.id_dokumen, a.urutan)) == list(zip(teks.id_dokumen, teks.urutan)) and len(e) == len(a)
    assert set(a.topik) - {-1} == set(kata.index)
    t = pd.read_csv(C.TEMUAN_CSV, dtype=str, keep_default_na=False)
    a = a.merge(t[["id_dokumen", "urutan", "judul", "halaman_mulai", "halaman_selesai", "isi"]],
                on=["id_dokumen", "urutan"], how="left", validate="1:1")
    assert a.isi.notna().all()
    a["kode"] = a.id_dokumen + " u" + a.urutan
    a["isi"] = [ILLEGAL_CHARACTERS_RE.sub(" ", x.replace("\r\n", "\n").replace("\r", "\n")) for x in a.isi]
    e = e / np.linalg.norm(e, axis=1, keepdims=True)
    a["kemiripan"] = np.nan
    for topik in sorted(set(a.topik) - {-1}):
        m = (a.topik == topik).to_numpy()
        c = e[m].mean(0)
        a.loc[m, "kemiripan"] = e[m] @ (c / np.linalg.norm(c))
    n_bagian = max(len(potong(x)) for x in a.isi)
    kol_teks = [f"teks_asli_{i}" for i in range(1, n_bagian + 1)]

    wb = Workbook()
    ket = wb.active
    ket.title = "keterangan"
    tulis(ket, [["hal", "isi"],
                ["Sumber", f"BERTopic {C.PILIHAN['nama']}: korpus A, {C.PILIHAN['opsi']}, n_neighbors="
                           f"{C.PILIHAN['n_neighbors']}, min_cluster_size={C.PILIHAN['min_cluster_size']}, seed "
                           f"{C.SEED_RUJUKAN}. Dipilih peneliti 01-12-2026."],
                ["Sifat", "Hasil model. Topik BUKAN kategori kelemahan tata kelola. Kolom berwarna di sheet ringkasan "
                          "diisi peneliti."],
                ["Kata teratas", "10 unigram dengan bobot c-TF-IDF tertinggi, dari teks_bow (sudah di-stem)."],
                ["Butir teratas", "Cosine tertinggi terhadap rata-rata embedding anggota topik. Dekat dengan pusat "
                                  "tidak berarti paling tepat mewakili makna topik."],
                ["Teks asli", "Kolom isi (temuan.csv), utuh. Bila panjang, bersambung ke teks_asli_2 dan seterusnya. "
                              "Sebagian butir masih memuat judul/pengantar bagian lain dan teks dari gambar."],
                ["Yang dibaca model", "Pengelompokan: embedding awal unit teks (batas 128 token). Kata topik: unit "
                                      f"teks {C.PILIHAN['opsi']} dari isi_model, bukan seluruh teks asli."],
                ["Outlier", "Butir yang tidak masuk topik mana pun (topik -1)."]], [18, 110])

    ring = wb.create_sheet("ringkasan")
    baris = [["id_topik", "ukuran", "10_kata_teratas", "jumlah_LHP", "5_butir_teratas"] + KOLOM_PENELITI]
    urut = {}
    for topik in sorted(set(a.topik)):
        g = a[a.topik == topik]
        g = g.sort_values("kemiripan", ascending=False, kind="stable") if topik >= 0 else g
        urut[topik] = g
        if topik >= 0:
            baris.append([int(topik), len(g), str(kata.loc[topik, "unigram"]).replace(" | ", ", "),
                          g.id_dokumen.nunique(), "\n".join(g.kode.head(N_TERATAS))] + [None] * len(KOLOM_PENELITI))
    tulis(ring, baris, [9, 8, 45, 11, 62, 28, 40, 22, 14, 14, 18, 30], isian=KOLOM_PENELITI)

    for topik in sorted(urut, key=lambda x: (x < 0, x)):
        g = urut[topik]
        ws = wb.create_sheet("outlier" if topik < 0 else f"topik_{topik}")
        awal = ["kode", "judul", "halaman_pdf"] if topik < 0 else ["peringkat", "kode", "judul", "halaman_pdf",
                                                                    "kemiripan_centroid"]
        isi_baris = [awal + kol_teks]
        for i, r in enumerate(g.itertuples(), 1):
            hal = f"{r.halaman_mulai}-{r.halaman_selesai}"
            judul = ILLEGAL_CHARACTERS_RE.sub(" ", r.judul)
            kepala = [r.kode, judul, hal] if topik < 0 else [i, r.kode, judul, hal, round(float(r.kemiripan), 4)]
            bagian = potong(r.isi)
            isi_baris.append(kepala + bagian + [None] * (n_bagian - len(bagian)))
        lebar = ([45, 40, 12] if topik < 0 else [10, 45, 40, 12, 12]) + [100] * n_bagian
        tulis(ws, isi_baris, lebar)
        for i in range(2, ws.max_row + 1):
            ws.row_dimensions[i].height = 220
    wb.save(XLSX)
    tambah_bentuk(XLSX)

    # periksa ulang dari berkas tersimpan: semua butir ada tepat sekali dan teksnya utuh
    wb = load_workbook(XLSX, read_only=True)
    baca = {}
    for nama in wb.sheetnames:
        if not (nama == "outlier" or nama.startswith("topik_")):
            continue
        it = wb[nama].iter_rows(values_only=True)
        head = list(next(it))
        for r in it:
            x = dict(zip(head, r))
            assert x["kode"] not in baca
            baca[x["kode"]] = "".join(x[k] or "" for k in kol_teks)
    assert set(baca) == set(a.kode), "butir hilang"
    beda = [k for k, v in zip(a.kode, a.isi) if baca[k] != v]
    assert not beda, f"teks berubah pada {len(beda)} butir, contoh {beda[:3]}"

    # penetapan seed rujukan untuk konfigurasi terpilih dan pembanding, disimpan di folder yang ikut repositori
    p = pilih(assign, C.PEMBANDING_BERTOPIC)[["id_dokumen", "urutan", "topik"]]
    a[["id_dokumen", "urutan", "topik"]].rename(columns={"topik": f"topik_{C.PILIHAN['nama']}"}).merge(
        p.rename(columns={"topik": f"topik_{C.PEMBANDING_BERTOPIC['nama']}"}), on=["id_dokumen", "urutan"],
        validate="1:1").to_csv(RUJUKAN, index=False, encoding="utf-8")

    print(f"tersimpan {XLSX.name}: {len(set(a.topik) - {-1})} topik, outlier {(a.topik < 0).sum()}/{len(a)}, "
          f"bagian teks maks {n_bagian}; {len(baca)} butir diperiksa ulang, teks utuh")
    for topik in sorted(set(a.topik) - {-1}):
        g = urut[topik]
        porsi = g.id_dokumen.value_counts().iloc[0] / len(g)
        print(f"  topik {topik}: ukuran {len(g)}, LHP {g.id_dokumen.nunique()}, porsi LHP terbesar {porsi:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tambah-bentuk", action="store_true", help="hanya menambah kolom bentuk kata ke berkas yang ada")
    ap.add_argument("--berkas", default=str(XLSX))
    x = ap.parse_args()
    if not x.tambah_bentuk:
        main()
    else:
        kunci = Path(x.berkas).with_name("~$" + Path(x.berkas).name)
        try:
            open(x.berkas, "r+b").close()
        except PermissionError:
            sys.exit(f"{Path(x.berkas).name} sedang dibuka (terkunci). Tutup di Excel lalu jalankan lagi.")
        if kunci.exists():
            print(f"catatan: berkas kunci {kunci.name} masih ada walau berkas dapat ditulis (kemungkinan sisa).")
        tambah_bentuk(x.berkas)
