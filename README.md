# Analisis Kualitas Udara DKI Jakarta (ISPU)

Analisis Indeks Standar Pencemar Udara (ISPU) DKI Jakarta periode 2023–2024 menggunakan
empat pendekatan pemodelan:

| Metode | Pertanyaan yang dijawab |
|---|---|
| Korelasi Pearson | Polutan mana yang paling berhubungan dengan nilai ISPU? |
| Regresi Linier | Seberapa baik PM2.5 dapat diperkirakan dari PM10 dan CO? |
| Simple Additive Weighting (SAW) | Stasiun mana yang kualitas udaranya paling baik? |
| ID3 (Pohon Keputusan) | Bagaimana aturan penentuan kategori ISPU dari kadar polutan? |
| Exponential Smoothing (SES & Holt) | Berapa rata-rata ISPU bulan berikutnya? |

Seluruh metode diimplementasikan langsung dengan NumPy dan pandas, tanpa library machine learning,
agar setiap langkah perhitungan sesuai dengan rumusnya.

## Dataset

[Air Quality Index in Jakarta](https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021)
(Kaggle). Sumber asli: Satu Data Jakarta, Dinas Lingkungan Hidup Provinsi DKI Jakarta.
Data harian dari 5 stasiun pemantau, Januari 2010 – Februari 2025. Detail kolom dan catatan kualitas
data ada di [`dataset_ispu_jakarta/README.md`](dataset_ispu_jakarta/README.md).

## Struktur

```
├── main.py                      # menjalankan seluruh pipeline
├── src/
│   ├── config.py                # path, periode, fitur, dan parameter metode
│   ├── preprocessing.py         # pembersihan data & agregasi bulanan
│   ├── korelasi_regresi.py      # korelasi Pearson, regresi sederhana & berganda
│   ├── saw.py                   # Simple Additive Weighting
│   ├── id3.py                   # pohon keputusan ID3
│   ├── exponential_smoothing.py # SES & Holt
│   └── utils.py                 # metrik evaluasi & penyimpanan output
├── dataset_ispu_jakarta/
│   ├── raw/                     # data asli dari Kaggle
│   └── processed/               # data hasil pre-processing (dibuat otomatis)
└── output/                      # dibuat otomatis
    ├── ringkasan_hasil.md       # ringkasan seluruh hasil
    ├── tabel/                   # tabel hasil tiap metode (.csv/.txt)
    ├── grafik/                  # visualisasi (.png)
    └── sampel_manual/           # sampel kecil untuk verifikasi perhitungan manual
```

## Menjalankan

Python 3.10 atau lebih baru.

```bash
pip install -r requirements.txt
python main.py
```

Semua parameter (periode, fitur, bobot SAW, grid parameter smoothing) diatur di `src/config.py`.

## Alur

1. **Pre-processing**
   - Filter periode 2023–2024.
   - Buang hari berkategori `TIDAK ADA DATA` dan hari dengan nilai polutan kosong.
   - Gabungkan kategori `SANGAT TIDAK SEHAT` dan `BERBAHAYA` ke `TIDAK SEHAT`.
   - Hitung rata-rata ISPU per bulan untuk runtun waktu.
2. **Korelasi**: koefisien Pearson antar PM2.5, PM10, CO, dan ISPU, beserta uji signifikansi t.
3. **Regresi**: PM2.5 terhadap PM10 (sederhana) dan terhadap PM10 + CO (berganda) dengan metode
   kuadrat terkecil. Evaluasi memakai pembagian data latih/uji 80:20.
4. **SAW**: 5 stasiun dinilai dengan 4 kriteria cost: rata-rata PM2.5, PM10, CO, dan persentase hari tidak sehat.
5. **ID3**: nilai polutan didiskretisasi dengan batas kategori ISPU (≤50, 51–100, >100), lalu pohon dibangun
   berdasarkan information gain. Evaluasi memakai data uji 20% yang dibagi secara stratified.
6. **Exponential Smoothing**: SES dan Holt dengan parameter terbaik dari grid search (MSE minimum).
   Hasil ramalan divalidasi dengan data aktual Januari–Februari 2025.

## Hasil Utama

| Metode | Hasil |
|---|---|
| Korelasi | PM2.5 berkorelasi sangat kuat dengan ISPU (r = 0,90), PM10 kuat (0,74), CO sedang (0,42) |
| Regresi | Berganda `PM2.5 = 19,36 + 0,92·PM10 + 0,85·CO`, R² uji = 0,66 |
| SAW | Terbaik: DKI3 Jagakarsa (V = 0,9437). Terburuk: DKI4 Lubang Buaya (V = 0,6393) |
| ID3 | Atribut akar PM2.5 (gain 0,78), akurasi data uji 95,4% |
| Exponential Smoothing | SES (α = 0,9) lebih baik dari Holt, MAPE validasi 8,7% vs 16,9% |

Rincian lengkap ada di `output/ringkasan_hasil.md`.
