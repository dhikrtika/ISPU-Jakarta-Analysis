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


# Tampilan hasil di terminal
def judul(teks: str) -> None:
    print(f"\n{'=' * 64}\n{teks}\n{'=' * 64}")


def tampilkan_preprocessing(data: dict) -> None:
    for row in data["ringkasan"].itertuples(index=False):
        print(f"  {row.dataset:<16}: {row.data_mentah:>6} baris mentah → {row.buang_nilai_kosong:>5} baris bersih")
    distribusi = ", ".join(f"{r.kategori} {r.jumlah_hari}" for r in data["distribusi"].itertuples(index=False))
    print(f"  Distribusi kategori : {distribusi}")
    print(f"  Runtun waktu        : {len(data['bulanan'])} bulan")


def tampilkan_korelasi_regresi(kr: dict) -> None:
    print("  Korelasi Pearson terhadap ISPU:")
    for row in kr["terhadap_ispu"].itertuples(index=False):
        print(f"    {row.variabel:<5} r = {row.r:7.4f}  p = {row.p_value:.2e}  ({row.interpretasi})")
    print(f"  Regresi linier (train {kr['n_train']}, test {kr['n_test']}):")
    for row in kr["regresi"].itertuples(index=False):
        print(f"    {row.model:<9}: {row.persamaan}")
        print(f"    {'':<9}  R² uji = {row.r2_test:.4f}, MAE = {row.mae_test:.4f}, RMSE = {row.rmse_test:.4f}")


def tampilkan_saw(hasil_saw: dict) -> None:
    print("  Peringkat kualitas udara stasiun:")
    for stasiun, row in hasil_saw["hasil"].iterrows():
        print(f"    {int(row['peringkat'])}. {stasiun:<22} V = {row['V']:.4f}")


def tampilkan_id3(hasil_id3: dict) -> None:
    print(f"  Entropy awal : {hasil_id3['entropy_awal']:.4f}")
    gain = hasil_id3["gain_akar"].drop_duplicates("atribut")
    print("  Gain akar    : " + " | ".join(f"{r.atribut} {r.gain:.4f}" for r in gain.itertuples(index=False)))
    print("  Pohon keputusan:")
    for baris in id3.pohon_ke_teks(hasil_id3["pohon"]).splitlines():
        print(f"    {baris}")
    print(f"  Akurasi data uji: {hasil_id3['akurasi']:.2%} ({hasil_id3['n_test']} data)")
    print("  Confusion matrix (baris = aktual, kolom = prediksi):")
    for baris in hasil_id3["confusion"].to_string().splitlines():
        print(f"    {baris}")


def tampilkan_es(hasil_es: dict) -> None:
    for row in hasil_es["perbandingan"].itertuples(index=False):
        print(f"  {row.model:<4} ({row.parameter}): MAPE latih = {row.MAPE:.2f}%, MAPE validasi = {row.MAPE_validasi:.2f}%")
    print("  Ramalan vs aktual:")
    for row in hasil_es["ramalan"].itertuples(index=False):
        print(f"    {row.periode}: aktual {row.aktual:6.2f} | SES {row.ramalan_ses:6.2f} | Holt {row.ramalan_holt:6.2f}")


def main() -> None:
    siapkan_folder()

    judul("[1/5] Pre-processing")
    data = preprocessing.jalankan()
    tampilkan_preprocessing(data)

    judul("[2/5] Korelasi & Regresi")
    kr = korelasi_regresi.jalankan(data["harian"])
    tampilkan_korelasi_regresi(kr)

    judul("[3/5] Simple Additive Weighting (SAW)")
    hasil_saw = saw.jalankan(data["stasiun"])
    tampilkan_saw(hasil_saw)

    judul("[4/5] ID3")
    hasil_id3 = id3.jalankan(data["harian"])
    tampilkan_id3(hasil_id3)

    judul("[5/5] Exponential Smoothing")
    hasil_es = exponential_smoothing.jalankan(data["bulanan"], data["bulanan_validasi"])
    tampilkan_es(hasil_es)

    ringkasan = tulis_ringkasan(data, kr, hasil_saw, hasil_id3, hasil_es)
    (config.OUTPUT_DIR / "ringkasan_hasil.md").write_text(ringkasan, encoding="utf-8")
    print(f"\nSelesai. Tabel & grafik tersimpan di: {config.OUTPUT_DIR.relative_to(config.ROOT)}/")


if __name__ == "__main__":
    main()
