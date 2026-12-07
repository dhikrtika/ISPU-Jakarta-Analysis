"""Konfigurasi path, periode analisis, dan parameter setiap metode."""

from pathlib import Path

import numpy as np

# Path
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "dataset_ispu_jakarta" / "raw"
PROCESSED_DIR = ROOT / "dataset_ispu_jakarta" / "processed"
OUTPUT_DIR = ROOT / "output"
TABEL_DIR = OUTPUT_DIR / "tabel"
GRAFIK_DIR = OUTPUT_DIR / "grafik"
SAMPEL_DIR = OUTPUT_DIR / "sampel_manual"

SEED = 42

# Periode analisis utama dan periode aktual untuk validasi peramalan
PERIODE_ANALISIS = ("2023-01-01", "2024-12-31")
PERIODE_VALIDASI = ("2025-01-01", "2025-02-28")

# Fitur yang dipakai
POLUTAN = ["pm25", "pm10", "co"]
KOLOM_ISPU = "ispu"
KOLOM_KATEGORI = "kategori"

# Kategori ISPU disederhanakan menjadi 3 kelas
PETA_KATEGORI = {
    "BAIK": "BAIK",
    "SEDANG": "SEDANG",
    "TIDAK SEHAT": "TIDAK SEHAT",
    "SANGAT TIDAK SEHAT": "TIDAK SEHAT",
    "BERBAHAYA": "TIDAK SEHAT",
}

# Regresi: memperkirakan PM2.5 dari polutan lain
REGRESI_Y = "pm25"
REGRESI_X_SEDERHANA = "pm10"
REGRESI_X_BERGANDA = ["pm10", "co"]
TEST_SIZE = 0.2

# SAW: (kode, kolom, tipe, bobot). Semua cost: makin kecil makin baik
SAW_KRITERIA = [
    ("C1", "rata_pm25", "cost", 0.35),
    ("C2", "rata_pm10", "cost", 0.25),
    ("C3", "rata_co", "cost", 0.15),
    ("C4", "persen_tidak_sehat", "cost", 0.25),
]

# ID3: diskretisasi nilai ISPU tiap polutan memakai batas kategori ISPU resmi
# (PermenLHK No. 14/2020): <=50 baik, 51-100 sedang, >100 tidak sehat
BATAS_DISKRET = [-np.inf, 50, 100, np.inf]
LABEL_DISKRET = ["Rendah", "Sedang", "Tinggi"]

# Exponential Smoothing: kandidat parameter untuk grid search
GRID_ALPHA = np.round(np.arange(0.1, 1.0, 0.1), 1)
GRID_BETA = np.round(np.arange(0.1, 1.0, 0.1), 1)

# Ukuran sampel untuk perhitungan manual di laporan
N_SAMPEL_REGRESI = 10
N_SAMPEL_ID3_PER_KELAS = 5
