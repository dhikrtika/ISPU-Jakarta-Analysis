"""Pipeline analisis kualitas udara (ISPU) DKI Jakarta.

Urutan: pre-processing → korelasi & regresi → SAW → ID3 → exponential smoothing.
Hasil tersimpan di folder output/ dan ringkasannya di output/ringkasan_hasil.md.
"""

import pandas as pd

from src import config, exponential_smoothing, id3, korelasi_regresi, preprocessing, saw
from src.utils import siapkan_folder


def tabel_md(df: pd.DataFrame, index: bool = False) -> str:
    """Ubah DataFrame menjadi tabel markdown (tanpa dependensi tambahan)."""
    if index:
        df = df.reset_index()
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)
    baris = [
        "| " + " | ".join(map(str, df.columns)) + " |",
        "|" + "---|" * len(df.columns),
        *("| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)),
    ]
    return "\n".join(baris)


def tulis_ringkasan(data, kr, hasil_saw, hasil_id3, hasil_es) -> str:
    awal, akhir = config.PERIODE_ANALISIS
    teks = [
        "# Ringkasan Hasil Analisis ISPU DKI Jakarta",
        f"Periode analisis: {awal} s.d. {akhir}. Validasi peramalan: {' s.d. '.join(config.PERIODE_VALIDASI)}.",
        "",
        "## 1. Pre-processing",
        tabel_md(data["ringkasan"]),
        "",
        tabel_md(data["distribusi"]),
        "",
        "## 2. Korelasi Pearson terhadap ISPU",
        tabel_md(kr["terhadap_ispu"]),
        "",
        f"## 3. Regresi Linier (train {kr['n_train']}, test {kr['n_test']})",
        tabel_md(kr["regresi"]),
        "",
        "## 4. SAW: Peringkat Kualitas Udara Stasiun",
        tabel_md(hasil_saw["kriteria"]),
        "",
        tabel_md(hasil_saw["matriks"], index=True),
        "",
        tabel_md(hasil_saw["hasil"], index=True),
        "",
        f"## 5. ID3 (train {hasil_id3['n_train']}, test {hasil_id3['n_test']})",
        f"Entropy awal: {hasil_id3['entropy_awal']:.4f}",
        "",
        tabel_md(hasil_id3["gain_akar"]),
        "",
        "```",
        id3.pohon_ke_teks(hasil_id3["pohon"]).rstrip(),
        "```",
        "",
        f"Akurasi data uji: {hasil_id3['akurasi']:.2%}",
        "",
        tabel_md(hasil_id3["confusion"], index=True),
        "",
        "## 6. Exponential Smoothing",
        tabel_md(hasil_es["perbandingan"]),
        "",
        tabel_md(hasil_es["ramalan"]),
        "",
    ]
    return "\n".join(teks)


def main() -> None:
    siapkan_folder()

    print("[1/5] Pre-processing")
    data = preprocessing.jalankan()

    print("[2/5] Korelasi & Regresi")
    kr = korelasi_regresi.jalankan(data["harian"])

    print("[3/5] SAW")
    hasil_saw = saw.jalankan(data["stasiun"])

    print("[4/5] ID3")
    hasil_id3 = id3.jalankan(data["harian"])

    print("[5/5] Exponential Smoothing")
    hasil_es = exponential_smoothing.jalankan(data["bulanan"], data["bulanan_validasi"])

    ringkasan = tulis_ringkasan(data, kr, hasil_saw, hasil_id3, hasil_es)
    (config.OUTPUT_DIR / "ringkasan_hasil.md").write_text(ringkasan, encoding="utf-8")
    print(f"\nSelesai. Ringkasan: {config.OUTPUT_DIR / 'ringkasan_hasil.md'}")


if __name__ == "__main__":
    main()
