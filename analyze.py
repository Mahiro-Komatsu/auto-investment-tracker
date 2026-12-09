import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_PATH = "market_data.db"

def run_analysis():
    conn = sqlite3.connect(DB_PATH)

    summary_query = """
    SELECT 
        t.ticker,
        t.name,
        t.asset_class,
        COUNT(p.date) AS days_recorded,
        MAX(p.date) AS latest_date,
        ROUND(MIN(p.close), 2) AS min_close,
        ROUND(MAX(p.close), 2) AS max_close,
        ROUND(AVG(p.volume), 0) AS avg_volume
    FROM tickers t
    JOIN daily_prices p ON t.ticker = p.ticker
    GROUP BY t.ticker, t.name, t.asset_class
    ORDER BY avg_volume DESC;
    """
    df_summary = pd.read_sql_query(summary_query, conn)
    print("=== Latest Asset Summary ===")
    print(df_summary.to_string(index=False))

    ts_query = """
    SELECT date, ticker, close
    FROM daily_prices
    ORDER BY date ASC;
    """
    df_ts = pd.read_sql_query(ts_query, conn)
    conn.close()

    df_pivot = df_ts.pivot(index="date", columns="ticker", values="close")
    df_returns = (df_pivot / df_pivot.iloc[0] - 1) * 100

    plt.figure(figsize=(10, 5))
    for col in df_returns.columns:
        plt.plot(pd.to_datetime(df_returns.index), df_returns[col], label=col, linewidth=1.8)

    latest_day = df_ts["date"].max()
    plt.title(f"Automated Asset Performance Tracker (Updated: {latest_day})")
    plt.ylabel("Cumulative Return (%)")
    plt.xlabel("Date")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("performance.png")
    print(f"Chart updated: performance.png (as of {latest_day})")

if __name__ == "__main__":
    run_analysis()