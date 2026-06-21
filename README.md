# Financial Distress & Early Warning in Russian Construction (RFSD)

Reproducible analysis of financial distress among the **15 largest Moscow-region
construction developers, 2015–2024**, built on the open **Russian Financial
Statements Database (RFSD)**. A 5-indicator early-warning system (EWS), a Chow
structural-break test, and an ARIMA + Monte-Carlo revenue forecast — all recomputed
from real RSBU statements, nothing hard-coded.

> Grew out of my bachelor thesis (Plekhanov Russian University of Economics):
> *"Statistical Analysis and Forecasting of the Financial Condition of Enterprises
> under Economic Instability."* This repo is the cleaned, reproducible core.

---

## Why this is interesting (the finding)

Classic Russian solvency norms (current ratio ≥ 1.5, autonomy ≥ 0.3, leverage ≤ 3)
**systematically misclassify construction developers as distressed** — because the
sector runs on project finance and escrow, not equity. In our panel, **autonomy is
breached by ~100% of firms every year** and the current ratio by ~85%. Taken at face
value, a textbook EWS would scream "crisis" in every single year.

So the useful signal is **not the level but the structural shift**. A Chow test on
pooled profitability (ROA) locates a **significant break in 2018–2020**
(F ≈ 3.5, p < 0.04) — matching the 2019 escrow/214-FZ reform and the 2020 shock,
*not* the years a naïve EWS would flag. That gap between "norm-breach base rate" and
"real regime change" is the point of the project.

## Headline results

| Result | Value |
|---|---|
| Panel | 15 firms · 2015–2024 · 137 firm-years (OKVED 41/42/43) |
| Autonomy norm (Kavt < 0.3) breach rate | ~92–100% every year |
| Strongest structural break (Chow, pooled ROA) | **2018**, F = 3.45, p = 0.035 |
| Velesstroy revenue forecast — walk-forward backtest | **MAPE 27.2%** (thesis: 26.1%) |
| Velesstroy one-step forecast (bootstrap, B=10k) | **158 bn RUB**, 95% CI 115–212 |
| Monte-Carlo median 2025–2026 (10k sims) | 171 → 173 bn RUB |

Full numbers and tables: [`reports/results.md`](reports/results.md).

![distress rate](reports/figures/01_distress_rate.png)
![Velesstroy forecast](reports/figures/03_velesstroy_forecast.png)

## Method

1. **Ratios** (`src/ratios.py`) — 10 RSBU ratios recomputed from raw line items.
2. **Early-warning system** (`src/ratios.py`) — 5 thresholds → 0–5 risk score →
   `distressed` flag; aggregated to an annual breach dashboard.
3. **Structural breaks** (`src/breaks.py`) — Chow test on pooled `ROA ~ year`,
   scanning candidate crisis years.
4. **Forecast** (`src/forecast.py`) — ARIMA(1,1,0) with a walk-forward MAPE backtest,
   a residual-bootstrap CI (B = 10,000), and a Monte-Carlo scenario fan (10,000 sims).

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/run_analysis.py          # regenerates reports/ + figures from the panel
```

The processed firm-year panel ships in `data/processed/`. To rebuild it from the
~50 GB source database, download the per-year RFSD parquet files and run
`python src/extract_rfsd.py --src <dir>` (see [`data/README.md`](data/README.md)).

## Data & license

Data: **RFSD**, CC BY 4.0 — Bondarkov, Ledenev & Skougarevskiy (2025),
*Scientific Data*, doi:10.1038/s41597-025-05150-1 (HuggingFace `irlspbru/RFSD`).
Code: MIT (see [LICENSE](LICENSE)).

---

### Кратко (RU)

Анализ финансового стресса 15 крупнейших застройщиков Москвы (2015–2024) на открытой
базе РСБУ-отчётности RFSD. Показано, что классические нормативы платёжеспособности
систематически «штрафуют» застройщиков из-за модели проектного финансирования
(нарушение Кавт ~100% ежегодно), поэтому полезен не уровень, а **структурный слом** —
тест Чоу находит значимый перелом в 2018–2020 (реформа эскроу/214-ФЗ, COVID).
Прогноз выручки (ARIMA + Монте-Карло + бутстреп) воспроизводимо даёт MAPE 27%.
Проект вырос из ВКР (РЭУ им. Плеханова).
