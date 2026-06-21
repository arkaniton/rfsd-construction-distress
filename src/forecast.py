"""Revenue forecasting for the Velesstroy case study.

Pipeline mirrors the thesis: ARIMA point forecast + walk-forward backtest (MAPE),
then a Monte-Carlo scenario fan and a bootstrap confidence interval. All numbers
are recomputed from the real RFSD revenue series — nothing is hard-coded.
"""
from __future__ import annotations
import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

warnings.filterwarnings("ignore")
RNG = np.random.default_rng(42)


def fit_arima(series: pd.Series, order=(1, 1, 0)):
    return ARIMA(series.astype(float), order=order).fit()


def backtest_one_step(series: pd.Series, order=(1, 1, 0), min_train: int = 6) -> dict:
    """Walk-forward one-step backtest; returns MAPE over the held-out tail."""
    vals = series.to_numpy(float)
    preds, actuals = [], []
    for i in range(min_train, len(vals)):
        fit = ARIMA(vals[:i], order=order).fit()
        preds.append(float(np.asarray(fit.forecast(1))[0]))
        actuals.append(vals[i])
    preds, actuals = np.array(preds), np.array(actuals)
    mape = float(np.mean(np.abs((actuals - preds) / actuals)) * 100)
    return {"mape_%": round(mape, 1), "n_test": len(actuals),
            "preds": preds.tolist(), "actuals": actuals.tolist()}


def monte_carlo_paths(series: pd.Series, order=(1, 1, 0), horizon: int = 2,
                      n_sims: int = 10000) -> dict:
    """Simulate `horizon`-year revenue paths by resampling ARIMA residuals."""
    fit = fit_arima(series, order)
    resid = np.asarray(fit.resid)[1:]  # drop differencing warm-up
    point = np.asarray(fit.forecast(horizon), dtype=float)
    sims = np.empty((n_sims, horizon))
    for h in range(horizon):
        shocks = RNG.choice(resid, size=n_sims, replace=True)
        sims[:, h] = point[h] + shocks * np.sqrt(h + 1)  # variance grows with horizon
    last_year = int(series.index.max())
    pct = {q: np.percentile(sims, q, axis=0).round(2).tolist() for q in (5, 50, 95)}
    return {
        "years": [last_year + h + 1 for h in range(horizon)],
        "point": point.round(2).tolist(),
        "p5": pct[5], "median": pct[50], "p95": pct[95], "n_sims": n_sims,
    }


def bootstrap_next_year(series: pd.Series, order=(1, 1, 0), B: int = 10000) -> dict:
    """Bootstrap CI for the one-step-ahead forecast via residual resampling."""
    fit = fit_arima(series, order)
    resid = np.asarray(fit.resid)[1:]
    base = float(np.asarray(fit.forecast(1))[0])
    draws = base + RNG.choice(resid, size=B, replace=True)
    return {"point": round(base, 2),
            "ci95": [round(float(np.percentile(draws, 2.5)), 2),
                     round(float(np.percentile(draws, 97.5)), 2)], "B": B}
