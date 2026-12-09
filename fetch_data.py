"""v2: fetch max-history monthly prices, convert to JPY, save as CSV.

The v1 SQLite database (market_data.db) is left untouched for reference;
v2 stores text CSV so diffs are reviewable and no binary is committed.
"""
from pathlib import Path

from investment.config import load_config
from investment.data import fetch_monthly_jpy, validate_prices

OUT = Path("data/monthly_prices_jpy.csv")


def main() -> None:
    cfg = load_config()
    prices, warnings = fetch_monthly_jpy(cfg)
    for w in warnings:
        print(f"WARNING: {w}")
    OUT.parent.mkdir(exist_ok=True)
    prices.to_csv(OUT, index_label="date")
    print(f"Saved {OUT}: {len(prices)} months, "
          f"{prices.index.min().date()} .. {prices.index.max().date()}, "
          f"columns={list(prices.columns)}")
    validate_prices(prices)


if __name__ == "__main__":
    main()
