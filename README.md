# Jakarta Air Quality (ISPU) Analysis, 2023-2024

Which pollutant drives Jakarta's air-quality index, which monitoring station has the cleanest air, and can next month's index be forecast? This project answers those questions with four statistical methods, all **implemented from scratch with NumPy and pandas** (no machine-learning libraries), so every step follows its formula.

![Daily ISPU in Jakarta](output/grafik/ispu_harian.png)

## Key results

| Method | Question | Result |
|---|---|---|
| Pearson correlation | Which pollutant relates most to the ISPU value? | PM2.5 r = **0.90**, PM10 r = 0.74, CO r = 0.42 (all significant at 5%) |
| Linear regression | Can PM2.5 be estimated from PM10 and CO? | `PM2.5 = 19.36 + 0.92·PM10 + 0.85·CO`, test R² = **0.66** (simple model: 0.58) |
| Simple Additive Weighting (SAW) | Which station has the best air? | Best: **DKI3 Jagakarsa** (V = 0.944). Worst: DKI4 Lubang Buaya (V = 0.639) |
| Exponential smoothing | Can next month's average ISPU be forecast? | Simple smoothing (α = 0.9) beat Holt: validation MAPE **8.7%** vs 16.9% |

<p>
<img src="output/grafik/korelasi_heatmap.png" width="48%">
<img src="output/grafik/saw_peringkat.png" width="48%">
</p>
<p>
<img src="output/grafik/regresi_pm10_pm25.png" width="48%">
<img src="output/grafik/es_peramalan.png" width="48%">
</p>

## Data

[Air Quality Index in Jakarta](https://www.kaggle.com/datasets/senadu34/air-quality-index-in-jakarta-2010-2021) (Kaggle), originally from Satu Data Jakarta / DKI Jakarta Environment Agency. Daily readings from 5 monitoring stations; I analysed 2023-2024 and kept January-February 2025 aside to check the forecasts.

Cleaning (`src/preprocessing.py`): of 731 days in the period, 546 days with complete pollutant data remained after removing "no data" days and missing values. The two most severe categories were merged into "Unhealthy" because they were too rare to analyse separately.

## Method

1. **Pre-processing:** period filter, removal of missing data, monthly averages for the time series.
2. **Correlation:** Pearson coefficients between PM2.5, PM10, CO and ISPU, with t-tests for significance.
3. **Regression:** simple and multiple least squares, evaluated on a held-out 20% test split (437 train / 109 test days).
4. **SAW:** five stations scored on four cost criteria (mean PM2.5, PM10, CO and share of unhealthy days).
5. **Exponential smoothing:** SES and Holt, with parameters chosen by grid search on training error, then checked against the actual January-February 2025 values.

## Limitations

- The forecast was validated on **only 2 months**, so the SES-vs-Holt gap is suggestive, not conclusive.
- SAW criteria weights (0.35 / 0.25 / 0.15 / 0.25) are a judgement call; different weights could change the ranking.
- About 25% of days were dropped for missing data, which may bias results if outages aren't random.
- R² = 0.66 means a third of PM2.5 variation is unexplained by PM10 and CO alone.

## Project structure

```
main.py                       runs the full pipeline
src/config.py                 paths, period, features, method parameters
src/preprocessing.py          cleaning and monthly aggregation
src/korelasi_regresi.py       correlation and regression
src/saw.py                    Simple Additive Weighting
src/exponential_smoothing.py  SES and Holt
output/                       tables (.csv), charts (.png), ringkasan_hasil.md
```

## Run it

Python 3.10+:

```bash
pip install -r requirements.txt
python main.py
```

Full numeric results are written to `output/ringkasan_hasil.md`.

## Author

Dhika Artika. 
