# Ringkasan Hasil Analisis ISPU DKI Jakarta
Periode analisis: 2023-01-01 s.d. 2024-12-31. Validasi peramalan: 2025-01-01 s.d. 2025-02-28.

## 1. Pre-processing
| dataset | data_mentah | filter_periode | buang_tidak_ada_data | buang_nilai_kosong |
|---|---|---|---|---|
| harian_jakarta | 5538 | 731 | 730 | 546 |
| harian_stasiun | 25865 | 3655 | 3628 | 3022 |
| runtun_waktu | 5538 | 731 | 730 | 730 |

| kategori | jumlah_hari |
|---|---|
| SEDANG | 380 |
| TIDAK SEHAT | 140 |
| BAIK | 26 |

## 2. Korelasi Pearson terhadap ISPU
| variabel | r | t_hitung | p_value | signifikan_5% | interpretasi |
|---|---|---|---|---|---|
| pm25 | 0.8997 | 48.0702 | 0.0000 | True | sangat kuat positif |
| pm10 | 0.7382 | 25.5205 | 0.0000 | True | kuat positif |
| co | 0.4223 | 10.8647 | 0.0000 | True | sedang positif |

## 3. Regresi Linier (train 437, test 109)
| model | persamaan | r2_train | r2_test | mae_test | rmse_test |
|---|---|---|---|---|---|
| Sederhana | PM2.5 = 26.8178 + 1.0241·PM10 | 0.5867 | 0.5783 | 10.9001 | 14.9573 |
| Berganda | PM2.5 = 19.3590 + 0.9158·PM10 + 0.8495·CO | 0.6316 | 0.6557 | 9.9580 | 13.5143 |

## 4. SAW: Peringkat Kualitas Udara Stasiun
| kode | kriteria | tipe | bobot |
|---|---|---|---|
| C1 | rata_pm25 | cost | 0.3500 |
| C2 | rata_pm10 | cost | 0.2500 |
| C3 | rata_co | cost | 0.1500 |
| C4 | persen_tidak_sehat | cost | 0.2500 |

| stasiun | rata_pm25 | rata_pm10 | rata_co | persen_tidak_sehat |
|---|---|---|---|---|
| DKI1 (Bunderan HI) | 72.5400 | 50.8800 | 15.5300 | 4.2200 |
| DKI2 (Kelapa Gading) | 73.6500 | 55.4600 | 10.7900 | 7.2500 |
| DKI3 (Jagakarsa) | 68.6400 | 51.9900 | 10.6000 | 4.7000 |
| DKI4 (Lubang Buaya) | 78.3100 | 60.6200 | 18.0900 | 18.6500 |
| DKI5 (Kebon Jeruk) | 79.3400 | 45.5900 | 18.7900 | 16.2400 |

| stasiun | C1 | C2 | C3 | C4 | V | peringkat |
|---|---|---|---|---|---|---|
| DKI3 (Jagakarsa) | 1.0000 | 0.8769 | 1.0000 | 0.8979 | 0.9437 | 1 |
| DKI1 (Bunderan HI) | 0.9462 | 0.8960 | 0.6825 | 1.0000 | 0.9075 | 2 |
| DKI2 (Kelapa Gading) | 0.9320 | 0.8220 | 0.9824 | 0.5821 | 0.8246 | 3 |
| DKI5 (Kebon Jeruk) | 0.8651 | 1.0000 | 0.5641 | 0.2599 | 0.7024 | 4 |
| DKI4 (Lubang Buaya) | 0.8765 | 0.7521 | 0.5860 | 0.2263 | 0.6393 | 5 |

## 5. Exponential Smoothing
| model | parameter | MAE | MSE | MAPE | MAPE_validasi |
|---|---|---|---|---|---|
| SES | alpha=0.9 | 9.8808 | 162.6603 | 11.0341 | 8.7313 |
| Holt | alpha=0.8, beta=0.7 | 11.9079 | 220.1042 | 13.1100 | 16.9170 |

| periode | aktual | ramalan_ses | ramalan_holt |
|---|---|---|---|
| 2025-01 | 61.1000 | 71.1600 | 60.1500 |
| 2025-02 | 70.4600 | 71.1600 | 47.7200 |
