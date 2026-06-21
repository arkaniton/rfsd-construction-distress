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

    lines = []
    lines.append("# Results — Construction-Sector Financial Distress (RFSD)\n")
    lines.append(f"Panel: **{panel['inn'].nunique()} firms**, "
                 f"**{panel['year'].min()}–{panel['year'].max()}**, "
                 f"{len(panel)} firm-years (OKVED 41/42/43, Moscow region).\n")

    lines.append("## 1. Early-warning distress over time\n")
    lines.append(vio.pipe(_md))
    lines.append(f"\nPeak distress: **{peak['distress_rate_%']:.0f}%** of firms flagged "
                 f"in **{int(peak['year'])}** (mean EWS score {peak['mean_ews_score']}).\n")

    lines.append("## 2. Structural-break (Chow) tests on pooled ROA ~ year\n")
    lines.append(chow.pipe(_md))
    if best_break is not None:
        sig = "significant" if best_break["significant_5pct"] else "not significant at 5%"
        lines.append(f"\nStrongest break at **{int(best_break['breakpoint'])}** "
                     f"(F={best_break['F']}, p={best_break['p_value']}, {sig}).\n")

    lines.append("## 3. Velesstroy revenue forecast\n")
    lines.append(f"- Walk-forward backtest MAPE: **{bt['mape_%']}%** over {bt['n_test']} years.")
    lines.append(f"- Bootstrap one-step forecast: **{boot['point']} bn RUB** "
                 f"(95% CI {boot['ci95'][0]}–{boot['ci95'][1]}, B={boot['B']}).")
    lines.append(f"- Monte-Carlo ({mc['n_sims']:,} sims) median for {mc['years']}: "
                 f"{mc['median']} bn RUB; 5–95% fan "
                 f"[{mc['p5']}] – [{mc['p95']}].\n")

    lines.append("## Figures\n")
    for fn in ("01_distress_rate.png", "02_indicator_breaches.png", "03_velesstroy_forecast.png"):
        lines.append(f"![{fn}](figures/{fn})")

    (OUT / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("✅ Analysis complete. See reports/results.md")
    print(f"   peak distress {peak['distress_rate_%']:.0f}% in {int(peak['year'])}; "
          f"backtest MAPE {bt['mape_%']}%")


if __name__ == "__main__":
    main()
