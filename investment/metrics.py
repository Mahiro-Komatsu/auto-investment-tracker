from __future__ import annotations

import numpy as np
import pandas as pd

MONTHS = 12


def cagr(monthly_rets: pd.Series) -> float:
    r = monthly_rets.dropna()
    if len(r) == 0:
        return float("nan")
    growth = float(np.prod(1 + r))
    return growth ** (MONTHS / len(r)) - 1


def volatility(monthly_rets: pd.Series) -> float:
    return float(monthly_rets.dropna().std(ddof=1) * np.sqrt(MONTHS))


def sharpe(monthly_rets: pd.Series, risk_free_annual: float = 0.0) -> float:
    r = monthly_rets.dropna()
    excess = r - risk_free_annual / MONTHS
    sd = excess.std(ddof=1)
    if sd == 0 or np.isnan(sd):
        return float("nan")
    return float(excess.mean() / sd * np.sqrt(MONTHS))


def sortino(monthly_rets: pd.Series, risk_free_annual: float = 0.0) -> float:
    r = monthly_rets.dropna()
    excess = r - risk_free_annual / MONTHS
    downside = excess[excess < 0]
    if len(downside) == 0:
        return float("nan")
    dd = np.sqrt(np.mean(downside**2))
    if dd == 0:
        return float("nan")
    return float(excess.mean() / dd * np.sqrt(MONTHS))


def max_drawdown(monthly_rets: pd.Series) -> float:
    r = monthly_rets.dropna()
    curve = (1 + r).cumprod()
    return float((curve / curve.cummax() - 1).min())


def rolling_annualized(monthly_rets: pd.Series, years: int = 10) -> pd.Series:
    window = years * MONTHS
    return (1 + monthly_rets).rolling(window).apply(np.prod, raw=True) ** (1 / years) - 1


def worst_periods(monthly_rets: pd.Series, months: int = 12, n: int = 3) -> pd.Series:
    total = (1 + monthly_rets).rolling(months).apply(np.prod, raw=True) - 1
    return total.nsmallest(n)


def summary_table(returns: pd.DataFrame, risk_free_annual: float = 0.0) -> pd.DataFrame:
    rows = []
    for col in returns.columns:
        r = returns[col].dropna()
        roll10 = rolling_annualized(r, 10).dropna()
        rows.append({
            "bucket": col,
            "months": len(r),
            "start": r.index.min(),
            "end": r.index.max(),
            "cagr": cagr(r),
            "volatility": volatility(r),
            "sharpe": sharpe(r, risk_free_annual),
            "sortino": sortino(r, risk_free_annual),
            "max_drawdown": max_drawdown(r),
            "worst_10y_annualized": float(roll10.min()) if len(roll10) else np.nan,
            "median_10y_annualized": float(roll10.median()) if len(roll10) else np.nan,
        })
    return pd.DataFrame(rows).set_index("bucket")


def portfolio_returns(returns: pd.DataFrame, weights: dict[str, float]) -> pd.Series:
    """Monthly-rebalanced policy portfolio returns over the common sample."""
    cols = [c for c in weights if c in returns.columns]
    sub = returns[cols].dropna()
    w = np.array([weights[c] for c in cols], dtype=float)
    w = w / w.sum()
    return pd.Series(sub.to_numpy() @ w, index=sub.index, name="portfolio")
