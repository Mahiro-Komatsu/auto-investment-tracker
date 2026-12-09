from __future__ import annotations

import numpy as np
import pandas as pd


def accumulate(monthly_rets: np.ndarray, contribution: float) -> np.ndarray:
    """Balance path when contributing at the start of each month."""
    balances = np.empty(len(monthly_rets))
    bal = 0.0
    for i, r in enumerate(monthly_rets):
        bal = (bal + contribution) * (1 + r)
        balances[i] = bal
    return balances


def path_max_drawdown(balances: np.ndarray, contribution: float) -> float:
    """Worst peak-to-trough fall of balance relative to contributions paid
    in up to that point is complex; here: drawdown of the balance series
    after removing the mechanical effect is approximated by drawdown of
    balance / cumulative contributions (value per yen contributed)."""
    months = np.arange(1, len(balances) + 1)
    ratio = balances / (contribution * months)
    peak = np.maximum.accumulate(ratio)
    return float(np.min(ratio / peak - 1))


def block_bootstrap_paths(monthly_rets: pd.Series, months: int, paths: int,
                          block_months: int = 12, seed: int = 42) -> np.ndarray:
    """Circular block bootstrap of monthly returns. Deterministic per seed."""
    r = monthly_rets.dropna().to_numpy(dtype=float)
    if len(r) < block_months:
        raise ValueError("not enough history for block bootstrap")
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(months / block_months))
    starts = rng.integers(0, len(r), size=(paths, n_blocks))
    offsets = np.arange(block_months)
    idx = (starts[:, :, None] + offsets[None, None, :]) % len(r)
    sampled = r[idx].reshape(paths, n_blocks * block_months)[:, :months]
    return sampled


def monte_carlo(monthly_rets: pd.Series, contribution: float, years_list: list[int],
                paths: int = 2000, block_months: int = 12, seed: int = 42) -> pd.DataFrame:
    rows = []
    for years in years_list:
        months = years * 12
        sampled = block_bootstrap_paths(monthly_rets, months, paths, block_months, seed)
        finals = np.empty(paths)
        drawdowns = np.empty(paths)
        for i in range(paths):
            bal = accumulate(sampled[i], contribution)
            finals[i] = bal[-1]
            drawdowns[i] = path_max_drawdown(bal, contribution)
        paid = contribution * months
        rows.append({
            "years": years,
            "contributions": paid,
            "p10": float(np.percentile(finals, 10)),
            "median": float(np.percentile(finals, 50)),
            "p90": float(np.percentile(finals, 90)),
            "prob_below_contributions": float(np.mean(finals < paid)),
            "median_path_max_drawdown": float(np.median(drawdowns)),
        })
    return pd.DataFrame(rows).set_index("years")


def historical_rolling(monthly_rets: pd.Series, contribution: float, years: int) -> pd.DataFrame:
    """Every historical start month: accumulate for `years`. No lookahead:
    each window uses only returns after its start."""
    r = monthly_rets.dropna()
    months = years * 12
    rows = []
    for start in range(0, len(r) - months + 1):
        window = r.iloc[start:start + months].to_numpy()
        final = accumulate(window, contribution)[-1]
        rows.append({"start": r.index[start], "final": final,
                     "contributions": contribution * months})
    return pd.DataFrame(rows)


def crash_scenarios(contribution: float, years: int = 40,
                    assumed_annual_return: float = 0.05,
                    crashes: tuple[float, ...] = (-0.30, -0.50)) -> pd.DataFrame:
    """Illustrative deterministic scenario: steady assumed return, one
    crash month at year 1 / midpoint / final year, contributions continue.
    This is an assumption exercise, not a forecast."""
    months = years * 12
    base_monthly = (1 + assumed_annual_return) ** (1 / 12) - 1
    timings = {"early (year 1)": 11, "midpoint": months // 2, "late (final year)": months - 12}
    rows = []
    no_crash = accumulate(np.full(months, base_monthly), contribution)[-1]
    rows.append({"scenario": "no crash", "crash": 0.0, "timing": "-",
                 "final": no_crash, "contributions": contribution * months})
    for crash in crashes:
        for label, at in timings.items():
            rets = np.full(months, base_monthly)
            rets[at] = (1 + base_monthly) * (1 + crash) - 1
            rows.append({"scenario": f"crash {crash:.0%}", "crash": crash,
                         "timing": label,
                         "final": accumulate(rets, contribution)[-1],
                         "contributions": contribution * months})
    return pd.DataFrame(rows)


def rebalance_backtest(returns: pd.DataFrame, weights: dict[str, float],
                       contribution: float, band_pp: float = 5.0,
                       cost_rate: float = 0.001) -> pd.DataFrame:
    """Walk-forward accumulation with monthly contributions.
    Strategies: no rebalance / annual rebalance / drift-band rebalance.
    Decisions at month t use only information up to t."""
    cols = [c for c in weights if c in returns.columns]
    sub = returns[cols].dropna()
    target = np.array([weights[c] for c in cols], dtype=float)
    target = target / target.sum()
    results = {}
    for strategy in ("none", "annual", "band"):
        holdings = np.zeros(len(cols))
        costs = 0.0
        rebalances = 0
        for i, (_, row) in enumerate(sub.iterrows()):
            holdings = holdings + contribution * target
            holdings = holdings * (1 + row.to_numpy(dtype=float))
            total = holdings.sum()
            if total <= 0:
                continue
            drift_pp = np.max(np.abs(holdings / total - target)) * 100
            do = (strategy == "annual" and (i + 1) % 12 == 0) or \
                 (strategy == "band" and drift_pp >= band_pp)
            if do:
                desired = total * target
                traded = np.abs(desired - holdings).sum() / 2
                cost = traded * cost_rate
                costs += cost
                holdings = desired * (1 - cost / total) if total else desired
                rebalances += 1
        results[strategy] = {
            "final": float(holdings.sum()),
            "contributions": contribution * len(sub),
            "rebalances": rebalances,
            "costs_paid": float(costs),
            "months": len(sub),
        }
    return pd.DataFrame(results).T
