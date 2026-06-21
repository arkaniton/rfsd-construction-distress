"""Financial ratios + the 5-indicator early-warning system (EWS).

Ratio formulas follow Russian RSBU analysis conventions (the same set used in the
underlying thesis). All inputs are in thousand RUB; ratios are dimensionless or %.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

from data import load_panel


def _safe_div(a: pd.Series, b: pd.Series) -> pd.Series:
    return a.div(b.replace(0, np.nan))


def compute_ratios(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Recompute all ratios directly from raw RSBU line items (self-contained,
    does not trust the pre-computed ratios.csv)."""
    if df is None:
        df = load_panel()
    out = df[["inn", "company", "year"]].copy()
    out["Kal"] = _safe_div(df["cash"], df["curr_liab"]).round(3)                      # cash ratio
    out["Kbl"] = _safe_div(df["cash"] + df["receivables"], df["curr_liab"]).round(3)   # quick ratio
    out["Ktl"] = _safe_div(df["curr_assets"], df["curr_liab"]).round(3)               # current ratio
    out["Kavt"] = _safe_div(df["equity"], df["assets"]).round(3)                       # autonomy
    out["Kfl"] = _safe_div(df["long_liab"] + df["curr_liab"], df["equity"]).round(3)   # leverage
    out["Kosos"] = _safe_div(df["equity"] - df["noncurr_assets"], df["curr_assets"]).round(3)  # own working cap
    out["Rpr"] = (_safe_div(df["sales_profit"], df["revenue"]) * 100).round(2)         # sales margin %
    out["ROA"] = (_safe_div(df["net_profit"], df["assets"]) * 100).round(2)            # return on assets %
    out["ROE"] = (_safe_div(df["net_profit"], df["equity"]) * 100).round(2)            # return on equity %
    out["Koa"] = _safe_div(df["revenue"], df["assets"]).round(3)                       # asset turnover
    return out


# ── Early-Warning System: 5 indicators with regulatory/industry thresholds ──────
# Each indicator fires (=1) when the firm-year breaches the threshold.
EWS_RULES = {
    "Ktl_lt_1_5":  ("Ktl",  lambda s: s < 1.5),   # weak short-term liquidity
    "Kavt_lt_0_3": ("Kavt", lambda s: s < 0.3),    # over-reliance on debt funding
    "ROA_lt_2":    ("ROA",  lambda s: s < 2.0),     # sub-scale profitability
    "ROE_lt_10":   ("ROE",  lambda s: s < 10.0),    # poor equity returns
    "Kfl_gt_3":    ("Kfl",  lambda s: s > 3.0),     # excessive financial leverage
}
EWS_DISTRESS_SCORE = 3  # >= 3 breached indicators => flagged "distressed"


def add_ews(ratios: pd.DataFrame) -> pd.DataFrame:
    out = ratios.copy()
    for name, (col, rule) in EWS_RULES.items():
        out[name] = rule(out[col]).astype("Int64")
    flag_cols = list(EWS_RULES)
    out["ews_score"] = out[flag_cols].sum(axis=1, min_count=1)
    out["distressed"] = (out["ews_score"] >= EWS_DISTRESS_SCORE).astype("Int64")
    return out


def violation_rates_by_year(ews: pd.DataFrame) -> pd.DataFrame:
    """Share of firms (%) breaching each indicator per year — the EWS dashboard."""
    g = ews.groupby("year")
    out = pd.DataFrame({"firms": g.size()})
    for name in EWS_RULES:
        out[name] = (g[name].mean() * 100).round(1)
    out["mean_ews_score"] = g["ews_score"].mean().round(2)
    out["distress_rate_%"] = (g["distressed"].mean() * 100).round(1)
    return out.reset_index()
