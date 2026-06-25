"""End-to-end analysis: regenerates ratios, EWS, structural-break tests, the
Velesstroy forecast, all figures, and writes reports/results.md.

Run:  python src/run_analysis.py
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
from data import load_panel, velesstroy_revenue
from ratios import compute_ratios, add_ews, violation_rates_by_year, EWS_RULES
from breaks import scan_breakpoints
from forecast import backtest_one_step, monte_carlo_paths, bootstrap_next_year
import figures as F

OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)


def _md(df: pd.DataFrame) -> str:
    """Minimal GitHub-flavoured markdown table (no external deps)."""
    cols = list(df.columns)
    head = "| " + " | ".join(map(str, cols)) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |"
            for r in df.itertuples(index=False)]
    return "\n".join([head, sep, *rows])


def main():
    panel = load_panel()
    ratios = compute_ratios(panel)
    ews = add_ews(ratios)
    vio = violation_rates_by_year(ews)

    ews.to_csv(OUT / "ews_scored.csv", index=False)
    vio.to_csv(OUT / "ews_by_year.csv", index=False)

    chow = scan_breakpoints(ratios, yvar="ROA")
    series = velesstroy_revenue()
    bt = backtest_one_step(series)
    mc = monte_carlo_paths(series, horizon=2, n_sims=10000)
    boot = bootstrap_next_year(series, B=10000)

    F.fig_distress_rate(vio)
    F.fig_indicator_heatmap(vio, EWS_RULES.keys())
    F.fig_forecast(series, mc, bt)

    peak = vio.loc[vio["distress_rate_%"].idxmax()]
    best_break = chow.loc[chow["F"].idxmax()] if len(chow) else None

    # Русские подписи показателей для таблиц отчёта (внутренние имена колонок — английские)
    vio_ru = vio.rename(columns={
        "year": "Год", "firms": "Компаний",
        "Ktl_lt_1_5": "Ктл<1.5, %", "Kavt_lt_0_3": "Кавт<0.3, %", "ROA_lt_2": "ROA<2, %",
        "ROE_lt_10": "ROE<10, %", "Kfl_gt_3": "Кфл>3, %",
        "mean_ews_score": "Средний балл EWS", "distress_rate_%": "Доля в стрессе, %"})
    chow_ru = chow.rename(columns={
        "breakpoint": "Точка слома", "yvar": "Показатель", "n1": "n до", "n2": "n после",
        "F": "F", "p_value": "p-значение", "significant_5pct": "Значим (5%)"})

    lines = []
    lines.append("# Результаты — финансовый стресс в строительной отрасли (RFSD)\n")
    lines.append(f"Панель: **{panel['inn'].nunique()} компаний**, "
                 f"**{panel['year'].min()}–{panel['year'].max()}**, "
                 f"{len(panel)} наблюдений «фирма-год» (ОКВЭД 41/42/43, Москва и область).\n")

    lines.append("## 1. Динамика финансового стресса (раннее предупреждение)\n")
    lines.append(vio_ru.pipe(_md))
    lines.append(f"\nПик стресса: **{peak['distress_rate_%']:.0f}%** компаний во флаге "
                 f"в **{int(peak['year'])}** году (средний балл EWS {peak['mean_ews_score']}).\n")

    lines.append("## 2. Тест Чоу на структурный слом (объединённая модель ROA ~ год)\n")
    lines.append(chow_ru.pipe(_md))
    if best_break is not None:
        sig = "значим" if best_break["significant_5pct"] else "не значим на уровне 5%"
        lines.append(f"\nСильнейший слом в **{int(best_break['breakpoint'])}** году "
                     f"(F={best_break['F']}, p={best_break['p_value']}, {sig}).\n")

    lines.append("## 3. Прогноз выручки «Велесстрой»\n")
    lines.append(f"- Walk-forward бэктест MAPE: **{bt['mape_%']}%** за {bt['n_test']} года.")
    lines.append(f"- Прогноз на 1 год (бутстреп): **{boot['point']} млрд ₽** "
                 f"(95% ДИ {boot['ci95'][0]}–{boot['ci95'][1]}, B={boot['B']}).")
    lines.append(f"- Монте-Карло ({mc['n_sims']:,} симуляций), медиана на {mc['years']}: "
                 f"{mc['median']} млрд ₽; веер 5–95% "
                 f"[{mc['p5']}] – [{mc['p95']}].\n")

    lines.append("## Графики\n")
    for fn in ("01_distress_rate.png", "02_indicator_breaches.png", "03_velesstroy_forecast.png"):
        lines.append(f"![{fn}](figures/{fn})")

    (OUT / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("✅ Готово. См. reports/results.md")
    print(f"   пик стресса {peak['distress_rate_%']:.0f}% в {int(peak['year'])}; "
          f"бэктест MAPE {bt['mape_%']}%")


if __name__ == "__main__":
    main()
