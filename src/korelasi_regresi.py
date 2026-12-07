"""Korelasi Pearson dan Regresi Linier (sederhana & berganda)."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.utils import mae, r2, rmse, simpan_grafik, simpan_tabel, split_acak

VARIABEL_KORELASI = [*config.POLUTAN, config.KOLOM_ISPU]


# Korelasi
def pearson(x: np.ndarray, y: np.ndarray) -> float:
    """r = Σ(x-x̄)(y-ȳ) / √(Σ(x-x̄)² · Σ(y-ȳ)²)"""
    dx, dy = x - x.mean(), y - y.mean()
    return float(np.sum(dx * dy) / np.sqrt(np.sum(dx**2) * np.sum(dy**2)))


def uji_signifikansi(r: float, n: int) -> tuple[float, float]:
    """Uji t: t = r√(n-2) / √(1-r²), dua sisi."""
    t = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
    p = 2 * stats.t.sf(abs(t), df=n - 2)
    return float(t), float(p)


def interpretasi(r: float) -> str:
    a = abs(r)
    tingkat = (
        "sangat lemah" if a < 0.2 else
        "lemah" if a < 0.4 else
        "sedang" if a < 0.6 else
        "kuat" if a < 0.8 else
        "sangat kuat"
    )
    return f"{tingkat} {'positif' if r >= 0 else 'negatif'}"


def matriks_korelasi(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [[pearson(df[a].to_numpy(), df[b].to_numpy()) for b in VARIABEL_KORELASI] for a in VARIABEL_KORELASI],
        index=VARIABEL_KORELASI,
        columns=VARIABEL_KORELASI,
    ).round(4)


def korelasi_terhadap_ispu(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for var in config.POLUTAN:
        r = pearson(df[var].to_numpy(), df[config.KOLOM_ISPU].to_numpy())
        t, p = uji_signifikansi(r, len(df))
        rows.append({"variabel": var, "r": round(r, 4), "t_hitung": round(t, 4), "p_value": p,
                     "signifikan_5%": p < 0.05, "interpretasi": interpretasi(r)})
    return pd.DataFrame(rows).sort_values("r", ascending=False, key=abs)


def plot_heatmap(matriks: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    im = ax.imshow(matriks, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(matriks)), matriks.columns)
    ax.set_yticks(range(len(matriks)), matriks.index)
    for i in range(len(matriks)):
        for j in range(len(matriks)):
            nilai = matriks.iat[i, j]
            warna = "white" if abs(nilai) > 0.6 else "black"
            ax.text(j, i, f"{nilai:.2f}", ha="center", va="center", fontsize=9, color=warna)
    fig.colorbar(im, ax=ax)
    ax.set_title("Matriks Korelasi Pearson")
    simpan_grafik(fig, "korelasi_heatmap")


# Regresi
def regresi_sederhana(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """b1 = Σ(x-x̄)(y-ȳ) / Σ(x-x̄)², b0 = ȳ - b1·x̄"""
    b1 = np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2)
    b0 = y.mean() - b1 * x.mean()
    return float(b0), float(b1)


def regresi_berganda(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Metode kuadrat terkecil: β = (XᵀX)⁻¹ Xᵀy, kolom pertama X adalah konstanta."""
    X = np.column_stack([np.ones(len(X)), X])
    return np.linalg.solve(X.T @ X, X.T @ y)


def prediksi_berganda(beta: np.ndarray, X: np.ndarray) -> np.ndarray:
    return beta[0] + X @ beta[1:]


def evaluasi(nama: str, persamaan: str, y_train, f_train, y_test, f_test) -> dict:
    return {
        "model": nama,
        "persamaan": persamaan,
        "r2_train": round(r2(y_train, f_train), 4),
        "r2_test": round(r2(y_test, f_test), 4),
        "mae_test": round(mae(y_test, f_test), 4),
        "rmse_test": round(rmse(y_test, f_test), 4),
    }


def plot_regresi(df: pd.DataFrame, b0: float, b1: float) -> None:
    x, y = df[config.REGRESI_X_SEDERHANA], df[config.REGRESI_Y]
    garis = np.linspace(x.min(), x.max(), 100)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.scatter(x, y, s=10, alpha=0.5, label="Data")
    ax.plot(garis, b0 + b1 * garis, color="tab:red", label=f"ŷ = {b0:.2f} + {b1:.4f}x")
    ax.set(title="Regresi Linier Sederhana PM2.5 terhadap PM10",
           xlabel="PM10 (ISPU)", ylabel="PM2.5 (ISPU)")
    ax.legend()
    simpan_grafik(fig, "regresi_pm10_pm25")


def jalankan(harian: pd.DataFrame) -> dict:
    # Korelasi
    matriks = matriks_korelasi(harian)
    terhadap_ispu = korelasi_terhadap_ispu(harian)
    simpan_tabel(matriks, "korelasi_matriks", index=True)
    simpan_tabel(terhadap_ispu, "korelasi_terhadap_ispu")
    plot_heatmap(matriks)

    # Regresi
    train, test = split_acak(harian, config.TEST_SIZE, config.SEED)
    y_tr, y_te = train[config.REGRESI_Y].to_numpy(), test[config.REGRESI_Y].to_numpy()

    x_tr, x_te = train[config.REGRESI_X_SEDERHANA].to_numpy(), test[config.REGRESI_X_SEDERHANA].to_numpy()
    b0, b1 = regresi_sederhana(x_tr, y_tr)
    hasil_sederhana = evaluasi(
        "Sederhana", f"PM2.5 = {b0:.4f} + {b1:.4f}·PM10",
        y_tr, b0 + b1 * x_tr, y_te, b0 + b1 * x_te,
    )

    X_tr, X_te = train[config.REGRESI_X_BERGANDA].to_numpy(), test[config.REGRESI_X_BERGANDA].to_numpy()
    beta = regresi_berganda(X_tr, y_tr)
    suku = " + ".join(f"{b:.4f}·{v.upper()}" for b, v in zip(beta[1:], config.REGRESI_X_BERGANDA))
    hasil_berganda = evaluasi(
        "Berganda", f"PM2.5 = {beta[0]:.4f} + {suku}",
        y_tr, prediksi_berganda(beta, X_tr), y_te, prediksi_berganda(beta, X_te),
    )

    tabel_regresi = pd.DataFrame([hasil_sederhana, hasil_berganda])
    simpan_tabel(tabel_regresi, "regresi_hasil")
    plot_regresi(train, b0, b1)

    # Sampel kecil untuk perhitungan manual
    sampel = harian.sample(config.N_SAMPEL_REGRESI, random_state=config.SEED)
    sampel = sampel[["tanggal", *VARIABEL_KORELASI]].sort_values("tanggal")
    sampel.to_csv(config.SAMPEL_DIR / "sampel_korelasi_regresi.csv", index=False)
    b0_s, b1_s = regresi_sederhana(sampel[config.REGRESI_X_SEDERHANA].to_numpy(), sampel[config.REGRESI_Y].to_numpy())
    r_s = pearson(sampel[config.REGRESI_X_SEDERHANA].to_numpy(), sampel[config.REGRESI_Y].to_numpy())
    simpan_tabel(pd.DataFrame([{"n": len(sampel), "r_pm10_pm25": round(r_s, 4),
                                "b0": round(b0_s, 4), "b1": round(b1_s, 4)}]), "sampel_regresi_hasil")

    return {
        "matriks": matriks,
        "terhadap_ispu": terhadap_ispu,
        "regresi": tabel_regresi,
        "n_train": len(train),
        "n_test": len(test),
    }
