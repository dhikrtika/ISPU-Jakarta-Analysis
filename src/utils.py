"""Fungsi bantu: metrik evaluasi, pembagian data, dan penyimpanan output."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config


def siapkan_folder() -> None:
    for folder in (config.PROCESSED_DIR, config.TABEL_DIR, config.GRAFIK_DIR, config.SAMPEL_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def simpan_tabel(df: pd.DataFrame, nama: str, index: bool = False) -> None:
    df.to_csv(config.TABEL_DIR / f"{nama}.csv", index=index)


def simpan_teks(teks: str, nama: str) -> None:
    (config.TABEL_DIR / f"{nama}.txt").write_text(teks, encoding="utf-8")


def simpan_grafik(fig: plt.Figure, nama: str) -> None:
    fig.savefig(config.GRAFIK_DIR / f"{nama}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def split_acak(df: pd.DataFrame, test_size: float, seed: int, stratify: str | None = None):
    """Bagi data menjadi train/test. Jika `stratify` diisi, proporsi kelas dijaga."""
    if stratify:
        test = df.groupby(stratify, group_keys=False).sample(frac=test_size, random_state=seed)
    else:
        test = df.sample(frac=test_size, random_state=seed)
    return df.drop(test.index), test


# Metrik evaluasi
def mae(y, f) -> float:
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(f))))


def mse(y, f) -> float:
    return float(np.mean((np.asarray(y) - np.asarray(f)) ** 2))


def rmse(y, f) -> float:
    return float(np.sqrt(mse(y, f)))


def mape(y, f) -> float:
    y, f = np.asarray(y), np.asarray(f)
    return float(np.mean(np.abs((y - f) / y)) * 100)


def r2(y, f) -> float:
    y, f = np.asarray(y), np.asarray(f)
    return float(1 - np.sum((y - f) ** 2) / np.sum((y - y.mean()) ** 2))
