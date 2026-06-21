# Data dictionary

All processed tables are derived from the **Russian Financial Statements Database
(RFSD)** — firm-level RSBU statements, released under **CC BY 4.0**
(Bondarkov, Ledenev & Skougarevskiy 2025, *Scientific Data*,
doi:10.1038/s41597-025-05150-1; HuggingFace `irlspbru/RFSD`).

Scope: the **15 largest Moscow-region construction developers** (OKVED 41/42/43),
**2015–2024**. Re-create `panel_raw.csv` from the source parquet with
`python src/extract_rfsd.py --src <dir>`.

## `panel_raw.csv` — firm-year panel (137 rows)
RSBU line items, thousand RUB unless noted.

| column | RSBU line | meaning |
|---|---|---|
| `inn` | — | taxpayer id (firm key) |
| `Год` | — | reporting year |
| `okved`, `region` | — | activity code / region |
| `Выручка_тыс` | 2110 | revenue |
| `ЧистПрибыль_тыс` | 2400 | net profit / loss |
| `Баланс_тыс` | 1600 | total assets |
| `Капитал_тыс` | 1300 | equity |
| `КрОбяз_тыс` | 1500 | current liabilities |
| `ДолгОбяз_тыс` | 1400 | long-term liabilities |
| `ОборАктивы_тыс` | 1200 | current assets |
| `ВнеобАктивы_тыс` | 1100 | non-current assets |
| `ДебЗадолж_тыс` | 1230 | receivables |
| `ДенСредства_тыс` | 1250 | cash |
| `КФВ_тыс` | 1240 | short-term investments |
| `Запасы_тыс` | 1210 | inventory |
| `ПрибПродаж_тыс` | 2200 | operating (sales) profit |

## `ratios.csv`
Pre-computed financial ratios + per-indicator pass/fail flags (`*_ok`). The project
recomputes these from `panel_raw.csv` in `src/ratios.py`, so this file is a
reference snapshot.

## `norm_violations_by_year.csv`
Share of firms (%) breaching each solvency/profitability norm, by year.

## `registry_top15.csv`, `dyn_*.csv`
Firm registry (coverage, revenue) and per-firm time series for current ratio,
autonomy and ROA.
