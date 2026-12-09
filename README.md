# Automated Investment Performance Tracker

An automated ETL pipeline that fetches daily stock and ETF prices, stores them in a relational **SQLite** database, and runs **SQL queries** to analyze cumulative returns.

## Architecture & Tech Stack
* **Data Collection (`fetch_data.py`):** Fetches historical and daily prices via `yfinance`.
* **Database (`market_data.db`):** SQLite database with normalized tables (`tickers` and `daily_prices`).
* **SQL Analysis (`analyze.py`):** Uses `JOIN` and `GROUP BY` to summarize asset performance and generate charts.
* **Automation (`.github/workflows/daily_update.yml`):** GitHub Actions runs daily to update the database and chart.

## Latest Performance Chart
![Performance Chart](performance.png)