# Results — Construction-Sector Financial Distress (RFSD)

Panel: **15 firms**, **2015–2024**, 137 firm-years (OKVED 41/42/43, Moscow region).

## 1. Early-warning distress over time

| year | firms | Ktl_lt_1_5 | Kavt_lt_0_3 | ROA_lt_2 | ROE_lt_10 | Kfl_gt_3 | mean_ews_score | distress_rate_% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 13 | 76.9 | 92.3 | 61.5 | 15.4 | 76.9 | 3.23 | 84.6 |
| 2016 | 13 | 84.6 | 100.0 | 61.5 | 23.1 | 100.0 | 3.69 | 100.0 |
| 2017 | 13 | 84.6 | 100.0 | 46.2 | 30.8 | 84.6 | 3.46 | 92.3 |
| 2018 | 15 | 100.0 | 100.0 | 26.7 | 26.7 | 66.7 | 3.2 | 93.3 |
| 2019 | 14 | 92.9 | 100.0 | 28.6 | 7.1 | 92.9 | 3.21 | 92.9 |
| 2020 | 14 | 92.9 | 92.9 | 57.1 | 28.6 | 78.6 | 3.5 | 92.9 |
| 2021 | 14 | 92.9 | 85.7 | 64.3 | 35.7 | 78.6 | 3.57 | 85.7 |
| 2022 | 13 | 76.9 | 84.6 | 46.2 | 30.8 | 76.9 | 3.15 | 76.9 |
| 2023 | 14 | 85.7 | 85.7 | 42.9 | 28.6 | 71.4 | 3.14 | 85.7 |
| 2024 | 14 | 78.6 | 92.9 | 78.6 | 50.0 | 71.4 | 3.71 | 85.7 |

Peak distress: **100%** of firms flagged in **2016** (mean EWS score 3.69).

## 2. Structural-break (Chow) tests on pooled ROA ~ year

| breakpoint | yvar | n1 | n2 | F | p_value | significant_5pct |
| --- | --- | --- | --- | --- | --- | --- |
| 2018 | ROA | 39 | 98 | 3.451 | 0.0346 | True |
| 2019 | ROA | 54 | 83 | 3.359 | 0.0378 | True |
| 2020 | ROA | 68 | 69 | 3.363 | 0.0376 | True |
| 2021 | ROA | 82 | 55 | 2.888 | 0.0592 | False |
| 2022 | ROA | 96 | 41 | 2.777 | 0.0658 | False |
| 2023 | ROA | 109 | 28 | 2.032 | 0.1351 | False |

Strongest break at **2018** (F=3.451, p=0.0346, significant).

## 3. Velesstroy revenue forecast

- Walk-forward backtest MAPE: **27.2%** over 4 years.
- Bootstrap one-step forecast: **158.27 bn RUB** (95% CI 115.2–212.42, B=10000).
- Monte-Carlo (10,000 sims) median for [2025, 2026]: [171.48, 172.66] bn RUB; 5–95% fan [[115.2, 93.06]] – [[212.42, 230.55]].

## Figures

![01_distress_rate.png](figures/01_distress_rate.png)
![02_indicator_breaches.png](figures/02_indicator_breaches.png)
![03_velesstroy_forecast.png](figures/03_velesstroy_forecast.png)