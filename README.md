# Automated Investment Performance Tracker

An automated ETL & quantitative analysis pipeline that fetches daily prices via `yfinance`, stores them in a relational **SQLite** database (`market_data.db`), and runs **SQL + Python** risk/return analytics daily via **GitHub Actions**.

## Latest Quantitative Analysis (Updated: 2026-12-08)

### 1. Risk & Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Total Return (%) |   Volatility (%) |   Sharpe Ratio |   Max Drawdown (%) |
|:---------|:-------------------|-------------------:|-----------------:|---------------:|-------------------:|
| SPY      | US Equity          |               7.19 |            15.16 |           0.54 |             -11.46 |
| QQQ      | Tech Equity        |               4.44 |            23.83 |           0.3  |             -19.9  |
| GLD      | Commodity          |             -11.05 |            29.79 |          -0.25 |             -34.89 |
| NVDA     | AI / Semiconductor |             -29.52 |            53.29 |          -0.41 |             -47.53 |
| TLT      | Bond               |              -4.67 |            10.03 |          -0.43 |             -12.47 |

### 2. Asset Correlation Matrix (Diversification Check)
| ticker   |   GLD |   NVDA |   QQQ |   SPY |   TLT |
|:---------|------:|-------:|------:|------:|------:|
| GLD      |  1    |   0.28 |  0.37 |  0.39 |  0.13 |
| NVDA     |  0.28 |   1    |  0.72 |  0.7  |  0.02 |
| QQQ      |  0.37 |   0.72 |  1    |  0.94 |  0.08 |
| SPY      |  0.39 |   0.7  |  0.94 |  1    |  0.16 |
| TLT      |  0.13 |   0.02 |  0.08 |  0.16 |  1    |

### 3. Performance & Risk-Return Visualization
![Performance Chart](performance.png)
