from __future__ import annotations

import numpy as np
import pandas as pd


def validate_prices(prices: pd.DataFrame) -> list[str]:
    """Return data-quality warnings. Raise on unusable data."""
    if prices.empty:
        raise ValueError("price frame is empty")
    if not prices.index.is_monotonic_increasing:
        raise ValueError("price index must be sorted ascending")
    if prices.index.has_duplicates:
        raise ValueError("duplicate dates in price data")
    warnings: list[str] = []
    for col in prices.columns:
        s = prices[col]
        if (s.dropna() <= 0).any():
            raise ValueError(f"non-positive prices in {col}")
        valid = s.dropna()
        interior = s.loc[valid.index.min():valid.index.max()] if len(valid) else s
        missing = int(interior.isna().sum())
        if missing:
            warnings.append(f"{col}: {missing} missing months inside coverage")
        # Gap check on monthly index
        idx = s.dropna().index
        if len(idx) > 1:
            gaps = pd.Series(idx).diff().dt.days
            if (gaps > 62).any():
                warnings.append(f"{col}: gap longer than ~2 months detected")
    return warnings


def to_jpy(prices_usd: pd.DataFrame, usdjpy: pd.Series) -> pd.DataFrame:
    """Convert USD prices to JPY. FX is aligned by date, forward-filled
    only from past values (no lookahead)."""
    fx = usdjpy.reindex(prices_usd.index).ffill()
    if fx.isna().any():
        # Drop leading rows where FX is unknown rather than back-filling.
        valid = fx.notna()
        prices_usd = prices_usd.loc[valid]
        fx = fx.loc[valid]
    return prices_usd.mul(fx, axis=0)


def monthly_returns(prices: pd.DataFrame, expense_ratios: dict[str, float] | None = None) -> pd.DataFrame:
    """Monthly simple returns, net of an annual expense-ratio drag."""
    rets = prices.pct_change()
    if expense_ratios:
        for col in rets.columns:
            er = expense_ratios.get(col, 0.0)
            if er:
                rets[col] = (1 + rets[col]) * (1 - er / 12) - 1
    return rets


def fetch_monthly_jpy(cfg: dict) -> tuple[pd.DataFrame, list[str]]:
    """Download max-history monthly dividend-adjusted prices via yfinance
    and convert USD buckets to JPY. Returns (prices_jpy, warnings)."""
    import yfinance as yf

    tickers = {name: b["ticker"] for name, b in cfg["buckets"].items()}
    fx_ticker = cfg["fx_ticker"]
    def download_one(symbol: str) -> pd.Series:
        import time
        for attempt in range(4):
            try:
                df = yf.download(symbol, period="max", interval="1mo",
                                 auto_adjust=True, progress=False)
                if df is not None and not df.empty:
                    close = df["Close"]
                    if isinstance(close, pd.DataFrame):
                        close = close.iloc[:, 0]
                    return close.dropna()
            except Exception:
                pass
            time.sleep(3 * (attempt + 1))
        return pd.Series(dtype=float)

    series: dict[str, pd.Series] = {}
    for name, ticker in tickers.items():
        close = download_one(ticker)
        if not close.empty:
            series[name] = close
    fx = download_one(fx_ticker)
    if fx.empty:
        raise RuntimeError(f"FX series {fx_ticker} download failed")
    if not series:
        raise RuntimeError("no bucket prices downloaded")

    usd = pd.DataFrame(series).sort_index()
    # Align FX to month starts used by price index
    fx.index = pd.to_datetime(fx.index)
    usd.index = pd.to_datetime(usd.index)
    jpy = to_jpy(usd, fx)
    # Drop the current, incomplete month to avoid partial-period returns.
    now = pd.Timestamp.now()
    jpy = jpy[jpy.index < now.to_period("M").to_timestamp()]
    warnings = validate_prices(jpy)
    return jpy, warnings
