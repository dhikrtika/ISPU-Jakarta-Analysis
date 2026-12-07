"""Simple Additive Weighting (SAW): peringkat kualitas udara 5 stasiun pemantau."""

import matplotlib.pyplot as plt
import pandas as pd

from src import config
from src.utils import simpan_grafik, simpan_tabel


def matriks_keputusan(stasiun: pd.DataFrame) -> pd.DataFrame:
    """Nilai tiap alternatif (stasiun) pada setiap kriteria."""
    return (
        stasiun.groupby("stasiun")
        .agg(
            rata_pm25=("pm25", "mean"),
            rata_pm10=("pm10", "mean"),
            rata_co=("co", "mean"),
            persen_tidak_sehat=(config.KOLOM_KATEGORI, lambda k: (k == "TIDAK SEHAT").mean() * 100),
        )
        .round(2)
    )


def normalisasi(matriks: pd.DataFrame) -> pd.DataFrame:
    """Benefit: r = x / max(x). Cost: r = min(x) / x."""
    r = pd.DataFrame(index=matriks.index)
    for kode, kolom, tipe, _ in config.SAW_KRITERIA:
        x = matriks[kolom]
        if tipe == "cost" and (x <= 0).any():
            raise ValueError(f"Kriteria cost '{kolom}' berisi nilai <= 0")
        r[kode] = x / x.max() if tipe == "benefit" else x.min() / x
    return r.round(4)


def hitung_preferensi(r: pd.DataFrame) -> pd.DataFrame:
    """V = Σ (w × r), diurutkan dari nilai tertinggi."""
    bobot = {kode: w for kode, _, _, w in config.SAW_KRITERIA}
    hasil = r.copy()
    hasil["V"] = sum(bobot[k] * r[k] for k in bobot).round(4)
    hasil["peringkat"] = hasil["V"].rank(ascending=False, method="min").astype(int)
    return hasil.sort_values("peringkat")


def plot_peringkat(hasil: pd.DataFrame) -> None:
    data = hasil.sort_values("V")
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.barh(data.index, data["V"], color="tab:green")
    for i, v in enumerate(data["V"]):
        ax.text(v + 0.005, i, f"{v:.4f}", va="center", fontsize=9)
    ax.set(title="Peringkat Kualitas Udara Stasiun (SAW)", xlabel="Nilai Preferensi (V)",
           xlim=(0, data["V"].max() * 1.15))
    simpan_grafik(fig, "saw_peringkat")


def jalankan(stasiun: pd.DataFrame) -> dict:
    bobot_total = sum(w for *_, w in config.SAW_KRITERIA)
    assert abs(bobot_total - 1) < 1e-9, "Total bobot SAW harus 1"

    kriteria = pd.DataFrame(config.SAW_KRITERIA, columns=["kode", "kriteria", "tipe", "bobot"])
    matriks = matriks_keputusan(stasiun)
    r = normalisasi(matriks)
    hasil = hitung_preferensi(r)

    simpan_tabel(kriteria, "saw_kriteria")
    simpan_tabel(matriks, "saw_matriks_keputusan", index=True)
    simpan_tabel(r, "saw_normalisasi", index=True)
    simpan_tabel(hasil, "saw_hasil", index=True)
    plot_peringkat(hasil)

    return {"kriteria": kriteria, "matriks": matriks, "hasil": hasil}
