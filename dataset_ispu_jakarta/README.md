# Dataset ISPU (Indeks Standar Pencemar Udara) DKI Jakarta

- **Sumber:** Kaggle, *Air Quality Index in Jakarta (2010–2021)* oleh `senadu34`
  https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021
- **Sumber asli:** Satu Data Jakarta (Dinas Lingkungan Hidup Provinsi DKI Jakarta)
- **Diunduh:** 7 Desember 2026. Versi file di Kaggle bertanggal 15 Mei 2025.
- **Periode:** 1 Januari 2010 – 28 Februari 2025, data harian.

Isi folder `raw/` adalah file asli yang belum diubah.

## File

| File | Isi | Baris |
|---|---|---|
| `ispu_dki1.csv` … `ispu_dki5.csv` | Data harian per stasiun | 5.173 per file |
| `ispu_dki_all.csv` | **Satu baris per hari**: stasiun dengan ISPU tertinggi hari itu | 5.538 |

Stasiun pemantau:
- DKI1 Bunderan HI
- DKI2 Kelapa Gading
- DKI3 Jagakarsa
- DKI4 Lubang Buaya
- DKI5 Kebon Jeruk

## Kolom

| Kolom | Keterangan |
|---|---|
| `tanggal` | Tanggal (YYYY-MM-DD) |
| `stasiun` | Nama stasiun |
| `pm25`, `pm10`, `so2`, `co`, `o3`, `no2` | Nilai ISPU per polutan |
| `max` | Nilai ISPU harian, yaitu nilai tertinggi dari semua polutan |
| `critical` | Polutan dengan nilai tertinggi |
| `categori` | BAIK / SEDANG / TIDAK SEHAT / SANGAT TIDAK SEHAT / BERBAHAYA / TIDAK ADA DATA |

## Folder

- `raw/`: data asli dari Kaggle, tidak diubah.
- `processed/`: hasil pre-processing, dibuat otomatis oleh `main.py`.

| File processed | Isi |
|---|---|
| `harian_jakarta.csv` | ISPU harian 2023–2024 dengan PM2.5, PM10, dan CO lengkap. Dipakai untuk korelasi, regresi, dan ID3 |
| `harian_stasiun.csv` | Data harian per stasiun 2023–2024. Dipakai untuk SAW |
| `bulanan_jakarta.csv` | Rata-rata ISPU per bulan 2023–2024. Dipakai untuk Exponential Smoothing |
| `bulanan_validasi_2025.csv` | Rata-rata ISPU Januari–Februari 2025, untuk validasi peramalan |

## Catatan periode 2023–2024 (periode analisis)

- PM2.5 sudah terukur hampir setiap hari dan menjadi polutan kritis di sekitar 90% hari.
- PM10 kosong total pada Mei–Agustus 2023. Hari-hari ini dibuang untuk korelasi, regresi, dan ID3.
  Runtun waktu tetap lengkap, karena hanya membutuhkan nilai ISPU.

## Catatan seluruh periode 2010–2025

1. **`ispu_dki_all.csv` bukan gabungan semua stasiun.** File ini berisi nilai harian tertinggi
   dari kelima stasiun, satu baris per hari. Angka ini yang biasa dipakai sebagai ISPU harian Jakarta.
   - Cocok untuk Exponential Smoothing, Korelasi, Regresi, dan ID3.
   - Untuk **SAW** (membandingkan 5 stasiun), pakai file per stasiun `ispu_dki1–5.csv`.
2. **File per stasiun tidak punya data tahun 2022.** File `ispu_dki_all.csv` tetap lengkap untuk 2022.
3. **PM2.5 kosong di sekitar 77% baris** jika dihitung untuk seluruh periode, karena baru rutin diukur
   sejak 2021. Kolom polutan lain hanya kosong sekitar 2–5%.
4. Sekitar 2.400 baris di file per stasiun berkategori `TIDAK ADA DATA` dengan `max = 0`. Baris ini harus dibuang.
5. Kategori `SANGAT TIDAK SEHAT` (207 baris) dan `BERBAHAYA` (1 baris) jumlahnya sedikit.
   Untuk ID3, kategori ini bisa digabung ke `TIDAK SEHAT`.
