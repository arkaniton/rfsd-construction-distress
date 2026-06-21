"""Chow test for structural breaks in industry-level profitability.

We pool all firm-years (n≈138) and regress ROA on a linear time trend, then test
whether the trend changes at a candidate crisis year. This is the panel-level
analogue of the structural-break analysis in the thesis (which found breaks in
2015 / 2020 / 2022-2024).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats


def _rss(y: np.ndarray, X: np.ndarray) -> float:
    model = sm.OLS(y, X, missing="drop").fit()
    return float(np.sum(model.resid ** 2))


def chow_test(df: pd.DataFrame, yvar: str = "ROA", breakpoint: int = 2020) -> dict:
    """Chow test on `yvar ~ const + year` split at `breakpoint` (rows with year
    >= breakpoint form the second regime)."""
    d = df[["year", yvar]].dropna().copy()
    d = d[np.isfinite(d[yvar])]
    y = d[yvar].to_numpy(float)
    X = sm.add_constant(d["year"].to_numpy(float))
    k = X.shape[1]

    mask2 = d["year"].to_numpy() >= breakpoint
    n1, n2 = int((~mask2).sum()), int(mask2.sum())
    if n1 <= k or n2 <= k:
        return {"breakpoint": breakpoint, "error": "too few obs in a regime"}

    rss_pooled = _rss(y, X)
    rss1 = _rss(y[~mask2], X[~mask2])
    rss2 = _rss(y[mask2], X[mask2])

    num = (rss_pooled - (rss1 + rss2)) / k
    den = (rss1 + rss2) / (n1 + n2 - 2 * k)
    F = num / den
    p = 1 - stats.f.cdf(F, k, n1 + n2 - 2 * k)
    return {
        "breakpoint": breakpoint, "yvar": yvar,
        "n1": n1, "n2": n2, "F": round(F, 3), "p_value": round(p, 4),
        "significant_5pct": bool(p < 0.05),
    }


def scan_breakpoints(df: pd.DataFrame, yvar: str = "ROA",
                     candidates=(2018, 2019, 2020, 2021, 2022, 2023)) -> pd.DataFrame:
    rows = [chow_test(df, yvar, bp) for bp in candidates]
    return pd.DataFrame([r for r in rows if "F" in r])
