import sqlite3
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

    cursor.execute("SELECT COUNT(*) FROM daily_prices")
    period = "1y" if cursor.fetchone()[0] == 0 else "5d"

    for ticker, _, _ in assets:
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        if df.empty:
            continue
        df = df.reset_index()
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        for _, row in df.iterrows():
            cursor.execute(
                "INSERT OR IGNORE INTO daily_prices VALUES (?, ?, ?, ?)",
                (row["Date"].strftime("%Y-%m-%d"), ticker, float(row["Close"]), int(row["Volume"]))
            )

    conn.commit()
    conn.close()
    print(f"Database updated successfully (fetch period: {period}).")

if __name__ == "__main__":
    fetch_and_store()