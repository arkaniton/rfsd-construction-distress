"""Figure generation for the report. Saves PNGs to reports/figures/."""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIGDIR = ROOT / "reports" / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "font.size": 10, "axes.grid": True,
                     "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False})
NAVY = "#1F3864"


def fig_distress_rate(vio, path="01_distress_rate.png"):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(vio["year"], vio["distress_rate_%"], color=NAVY, alpha=0.85)
    ax2 = ax.twinx()
    ax2.plot(vio["year"], vio["mean_ews_score"], color="#C0392B", marker="o", lw=2,
             label="Средний балл EWS")
    ax.set_ylabel("Компаний в стрессе, %"); ax2.set_ylabel("Средний балл EWS (0–5)")
    ax.set_xlabel("Год"); ax2.grid(False)
    ax.set_title("Доля застройщиков в финансовом стрессе, 2015–2024")
    ax2.legend(loc="upper left")
    fig.tight_layout(); fig.savefig(FIGDIR / path); plt.close(fig)
    return path


def fig_indicator_heatmap(vio, rule_names, path="02_indicator_breaches.png"):
    M = vio.set_index("year")[list(rule_names)].T.astype(float)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    im = ax.imshow(M.values, aspect="auto", cmap="Reds", vmin=0, vmax=100)
    ax.set_xticks(range(len(M.columns))); ax.set_xticklabels(M.columns)
    ax.set_yticks(range(len(M.index))); ax.set_yticklabels(M.index)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M.values[i,j]:.0f}", ha="center", va="center",
                    color="white" if M.values[i, j] > 55 else "black", fontsize=8)
    ax.set_title("Доля компаний, нарушающих каждый индикатор EWS (%)")
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    fig.tight_layout(); fig.savefig(FIGDIR / path); plt.close(fig)
    return path


def fig_forecast(series, mc, bt, path="03_velesstroy_forecast.png"):
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.plot(series.index, series.values, color=NAVY, marker="o", lw=2, label="Факт. выручка")
    yrs = mc["years"]
    ax.plot(yrs, mc["median"], color="#C0392B", marker="s", lw=2, label="Медиана Монте-Карло")
    ax.fill_between(yrs, mc["p5"], mc["p95"], color="#C0392B", alpha=0.15,
                    label="Сценарный веер 5–95%")
    ax.set_title(f"Выручка «Велесстрой»: прогноз ARIMA(1,1,0) + Монте-Карло "
                 f"(бэктест MAPE {bt['mape_%']}%)")
    ax.set_xlabel("Год"); ax.set_ylabel("Выручка, млрд ₽"); ax.legend()
    fig.tight_layout(); fig.savefig(FIGDIR / path); plt.close(fig)
    return path
