"""Exponential Smoothing: Single (SES) dan Double/Holt untuk peramalan ISPU bulanan."""

from itertools import product

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config
from src.utils import mae, mape, mse, simpan_grafik, simpan_tabel

# Holt butuh 2 data awal untuk inisialisasi, jadi evaluasi kedua model dimulai dari t = 3
MULAI_EVALUASI = 2


def ses(y: np.ndarray, alpha: float) -> tuple[np.ndarray, float]:
    """F(t+1) = α·Y(t) + (1-α)·F(t), dengan F(1) = Y(1).
    Mengembalikan ramalan tiap periode dan ramalan periode berikutnya."""
    f = np.empty(len(y))
    f[0] = y[0]
    for t in range(1, len(y)):
        f[t] = alpha * y[t - 1] + (1 - alpha) * f[t - 1]
    berikutnya = alpha * y[-1] + (1 - alpha) * f[-1]
    return f, float(berikutnya)


def holt(y: np.ndarray, alpha: float, beta: float) -> tuple[pd.DataFrame, float, float]:
    """L(t) = α·Y(t) + (1-α)·(L(t-1) + T(t-1))
    T(t) = β·(L(t) - L(t-1)) + (1-β)·T(t-1)
    F(t+m) = L(t) + m·T(t), inisialisasi L(1) = Y(1), T(1) = Y(2) - Y(1)."""
    n = len(y)
    level, tren, f = np.empty(n), np.empty(n), np.full(n, np.nan)
    level[0], tren[0] = y[0], y[1] - y[0]
    for t in range(1, n):
        f[t] = level[t - 1] + tren[t - 1]
        level[t] = alpha * y[t] + (1 - alpha) * (level[t - 1] + tren[t - 1])
        tren[t] = beta * (level[t] - level[t - 1]) + (1 - beta) * tren[t - 1]
    detail = pd.DataFrame({"aktual": y, "level": level, "tren": tren, "ramalan": f})
    return detail, float(level[-1]), float(tren[-1])


def evaluasi(y: np.ndarray, f: np.ndarray) -> dict:
    y, f = y[MULAI_EVALUASI:], f[MULAI_EVALUASI:]
    return {"MAE": mae(y, f), "MSE": mse(y, f), "MAPE": mape(y, f)}


def cari_alpha_ses(y: np.ndarray) -> pd.DataFrame:
    rows = [{"alpha": a, **evaluasi(y, ses(y, a)[0])} for a in config.GRID_ALPHA]
    return pd.DataFrame(rows).sort_values("MSE")


def cari_parameter_holt(y: np.ndarray) -> pd.DataFrame:
    rows = []
    for a, b in product(config.GRID_ALPHA, config.GRID_BETA):
        detail, _, _ = holt(y, a, b)
        rows.append({"alpha": a, "beta": b, **evaluasi(y, detail["ramalan"].to_numpy())})
    return pd.DataFrame(rows).sort_values("MSE")


def plot_peramalan(bulanan, f_ses, f_holt, validasi, ramalan_ses, ramalan_holt) -> None:
    periode = list(bulanan["periode"])
    periode_val = list(validasi["periode"])
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(periode, bulanan[config.KOLOM_ISPU], "o-", label="Aktual", color="black")
    ax.plot(periode, f_ses, "--", label="SES", color="tab:blue")
    ax.plot(periode, f_holt, "--", label="Holt", color="tab:orange")
    ax.plot(periode_val, validasi[config.KOLOM_ISPU], "o", color="black", mfc="white", label="Aktual 2025")
    ax.plot(periode_val, ramalan_ses, "s", color="tab:blue", label="Ramalan SES")
    ax.plot(periode_val, ramalan_holt, "^", color="tab:orange", label="Ramalan Holt")
    ax.axvline(len(periode) - 0.5, color="gray", lw=0.8, ls=":")
    ax.set(title="Peramalan Rata-rata ISPU Bulanan DKI Jakarta", xlabel="Periode", ylabel="ISPU")
    ax.tick_params(axis="x", rotation=60)
    ax.legend(ncol=3, fontsize=8)
    simpan_grafik(fig, "es_peramalan")


def jalankan(bulanan: pd.DataFrame, validasi: pd.DataFrame) -> dict:
    y = bulanan[config.KOLOM_ISPU].to_numpy()
    h = len(validasi)

    # SES: ramalan datar untuk semua periode ke depan
    grid_ses = cari_alpha_ses(y)
    alpha_ses = float(grid_ses.iloc[0]["alpha"])
    f_ses, berikutnya_ses = ses(y, alpha_ses)
    ramalan_ses = np.full(h, berikutnya_ses)

    # Holt: ramalan mengikuti tren
    grid_holt = cari_parameter_holt(y)
    alpha_holt, beta_holt = float(grid_holt.iloc[0]["alpha"]), float(grid_holt.iloc[0]["beta"])
    detail_holt, level, tren = holt(y, alpha_holt, beta_holt)
    ramalan_holt = np.array([level + m * tren for m in range(1, h + 1)])

    aktual_val = validasi[config.KOLOM_ISPU].to_numpy()
    perbandingan = pd.DataFrame([
        {"model": "SES", "parameter": f"alpha={alpha_ses}", **evaluasi(y, f_ses),
         "MAPE_validasi": mape(aktual_val, ramalan_ses)},
        {"model": "Holt", "parameter": f"alpha={alpha_holt}, beta={beta_holt}",
         **evaluasi(y, detail_holt["ramalan"].to_numpy()),
         "MAPE_validasi": mape(aktual_val, ramalan_holt)},
    ]).round(4)

    ramalan = pd.DataFrame({
        "periode": validasi["periode"],
        "aktual": aktual_val,
        "ramalan_ses": ramalan_ses.round(2),
        "ramalan_holt": ramalan_holt.round(2),
    })

    detail_ses = bulanan.assign(ramalan_ses=f_ses.round(4))
    detail_holt.insert(0, "periode", bulanan["periode"])

    simpan_tabel(grid_ses.round(4), "es_grid_ses")
    simpan_tabel(grid_holt.round(4), "es_grid_holt")
    simpan_tabel(detail_ses, "es_detail_ses")
    simpan_tabel(detail_holt.round(4), "es_detail_holt")
    simpan_tabel(perbandingan, "es_perbandingan")
    simpan_tabel(ramalan, "es_ramalan_validasi")
    plot_peramalan(bulanan, f_ses, detail_holt["ramalan"], validasi, ramalan_ses, ramalan_holt)

    return {"perbandingan": perbandingan, "ramalan": ramalan}
