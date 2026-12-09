import sqlite3
import time
import yfinance as yf
import pandas as pd

DB_PATH = "market_data.db"

def init_db(conn):
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tickers (
        ticker TEXT PRIMARY KEY,
        name TEXT,
        asset_class TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS daily_prices (
        date TEXT,
        ticker TEXT,
        close REAL,
        volume INTEGER,
        PRIMARY KEY (date, ticker),
        FOREIGN KEY (ticker) REFERENCES tickers(ticker)
    )
    """)
    conn.commit()

def download_with_retry(ticker, period, retries=5):
    for attempt in range(retries):
        try:
            df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
            if not df.empty:
                return df
        except Exception as e:
            print(f"Retry {attempt + 1}/{retries} for {ticker} due to: {e}")
        time.sleep(3)
    return pd.DataFrame()

def fetch_and_store():
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    cursor = conn.cursor()

    assets = [
        ("SPY", "S&P 500 ETF", "US Equity"),
        ("QQQ", "NASDAQ 100 ETF", "Tech Equity"),
        ("GLD", "SPDR Gold Shares", "Commodity"),
        ("TLT", "20+ Year Treasury Bond", "Bond"),
        ("NVDA", "NVIDIA Corp.", "AI / Semiconductor")
    ]
    cursor.executemany("INSERT OR REPLACE INTO tickers VALUES (?, ?, ?)", assets)

    for ticker, _, _ in assets:
        cursor.execute("SELECT COUNT(*) FROM daily_prices WHERE ticker = ?", (ticker,))
        period = "1y" if cursor.fetchone()[0] < 100 else "5d"

        print(f"Fetching {ticker} (period: {period})...")
        df = download_with_retry(ticker, period)
        if df.empty:
            print(f"Warning: No data retrieved for {ticker}")
            continue
        df = df.reset_index()
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        for _, row in df.iterrows():
            cursor.execute(
                "INSERT OR IGNORE INTO daily_prices VALUES (?, ?, ?, ?)",
                (row["Date"].strftime("%Y-%m-%d"), ticker, float(row["Close"]), int(row["Volume"]))
            )
        time.sleep(2)

    conn.commit()
    conn.close()
    print("Database updated successfully.")

if __name__ == "__main__":
    fetch_and_store()