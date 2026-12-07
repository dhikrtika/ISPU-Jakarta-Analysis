"""Pre-processing data ISPU: muat, filter periode, bersihkan, dan agregasi bulanan."""

import matplotlib.pyplot as plt
import pandas as pd

from src import config
from src.utils import simpan_grafik, simpan_tabel

FILE_HARIAN = "ispu_dki_all.csv"  # ISPU harian Jakarta (stasiun dengan nilai tertinggi)
FILE_STASIUN = [f"ispu_dki{i}.csv" for i in range(1, 6)]

RENAME = {"max": config.KOLOM_ISPU, "critical": "polutan_kritis"}
KOLOM_AKHIR = ["tanggal", "stasiun", *config.POLUTAN, config.KOLOM_ISPU, "polutan_kritis", config.KOLOM_KATEGORI]


def muat_harian() -> pd.DataFrame:
    return pd.read_csv(config.RAW_DIR / FILE_HARIAN, parse_dates=["tanggal"])


def muat_stasiun() -> pd.DataFrame:
    return pd.concat(
        [pd.read_csv(config.RAW_DIR / f, parse_dates=["tanggal"]) for f in FILE_STASIUN],
        ignore_index=True,
    )


def bersihkan(
    df: pd.DataFrame,
    periode: tuple[str, str],
    nama: str,
    kolom_wajib: list[str] = config.POLUTAN,
) -> tuple[pd.DataFrame, dict]:
    """Filter periode, buang baris tanpa data atau dengan nilai kosong pada
    `kolom_wajib`, lalu sederhanakan kategori."""
    log = {"dataset": nama, "data_mentah": len(df)}
    df = df.rename(columns=RENAME)

    df = df[df["tanggal"].between(*periode)]
    log["filter_periode"] = len(df)

    df = df[df["categori"] != "TIDAK ADA DATA"]
    log["buang_tidak_ada_data"] = len(df)

    df = df.dropna(subset=kolom_wajib)
    log["buang_nilai_kosong"] = len(df)

    df[config.KOLOM_KATEGORI] = df["categori"].map(config.PETA_KATEGORI)
    df = df[KOLOM_AKHIR].sort_values(["tanggal", "stasiun"]).reset_index(drop=True)
    return df, log


def agregasi_bulanan(harian: pd.DataFrame) -> pd.DataFrame:
    """Rata-rata ISPU per bulan sebagai data runtun waktu."""
    bulanan = (
        harian.set_index("tanggal")[config.KOLOM_ISPU]
        .resample("MS")
        .mean()
        .round(2)
        .reset_index()
    )
    bulanan["periode"] = bulanan["tanggal"].dt.strftime("%Y-%m")
    return bulanan[["periode", config.KOLOM_ISPU]]


def plot_ispu_harian(harian: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(harian["tanggal"], harian[config.KOLOM_ISPU], lw=0.8, color="tab:blue")
    for batas, warna in [(50, "tab:green"), (100, "tab:orange"), (200, "tab:red")]:
        ax.axhline(batas, ls="--", lw=0.8, color=warna)
    ax.set(title="ISPU Harian DKI Jakarta", xlabel="Tanggal", ylabel="ISPU")
    simpan_grafik(fig, "ispu_harian")


def jalankan() -> dict:
    raw_harian = muat_harian()
    harian, log_harian = bersihkan(raw_harian, config.PERIODE_ANALISIS, "harian_jakarta")
    stasiun, log_stasiun = bersihkan(muat_stasiun(), config.PERIODE_ANALISIS, "harian_stasiun")

    # Runtun waktu hanya butuh nilai ISPU, sehingga hari dengan polutan kosong tetap dipakai
    ispu_saja = [config.KOLOM_ISPU]
    runtun, log_runtun = bersihkan(raw_harian, config.PERIODE_ANALISIS, "runtun_waktu", ispu_saja)
    validasi, _ = bersihkan(raw_harian, config.PERIODE_VALIDASI, "validasi", ispu_saja)

    bulanan = agregasi_bulanan(runtun)
    bulanan_validasi = agregasi_bulanan(validasi)

    harian.to_csv(config.PROCESSED_DIR / "harian_jakarta.csv", index=False)
    stasiun.to_csv(config.PROCESSED_DIR / "harian_stasiun.csv", index=False)
    bulanan.to_csv(config.PROCESSED_DIR / "bulanan_jakarta.csv", index=False)
    bulanan_validasi.to_csv(config.PROCESSED_DIR / "bulanan_validasi_2025.csv", index=False)

    ringkasan = pd.DataFrame([log_harian, log_stasiun, log_runtun])
    distribusi = harian[config.KOLOM_KATEGORI].value_counts().rename_axis("kategori").reset_index(name="jumlah_hari")
    simpan_tabel(ringkasan, "preprocessing_ringkasan")
    simpan_tabel(distribusi, "preprocessing_distribusi_kategori")
    simpan_tabel(harian[[*config.POLUTAN, config.KOLOM_ISPU]].describe().round(2), "preprocessing_statistik", index=True)
    plot_ispu_harian(runtun)

    return {
        "harian": harian,
        "stasiun": stasiun,
        "bulanan": bulanan,
        "bulanan_validasi": bulanan_validasi,
        "ringkasan": ringkasan,
        "distribusi": distribusi,
    }
