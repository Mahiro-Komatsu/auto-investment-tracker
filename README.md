# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-22)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |          nan |          nan |            15.32 |     0.29 |       -11.46 |         nan | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |          nan |          nan |            23.84 |     0.19 |       -19.9  |         nan | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |          nan |          nan |            10.02 |    -0.27 |       -12.47 |         nan | Downtrend (<SMA50) | WAIT (Weak Trend) |
| GLD      | Commodity          |          nan |          nan |            29.89 |    -0.32 |       -34.89 |         nan | Downtrend (<SMA50) | WAIT (Weak Trend) |
| NVDA     | AI / Semiconductor |          nan |          nan |            53.13 |    -0.52 |       -49.3  |         nan | Downtrend (<SMA50) | WAIT (Weak Trend) |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `4.49%` | **Annualized Volatility:** `19.29%` | **Portfolio Sharpe Ratio:** `0.23`

| Ticker   |   Recommended Weight (%) |
|:---------|-------------------------:|
| QQQ      |                       50 |
| SPY      |                       50 |
| GLD      |                        0 |
| NVDA     |                        0 |
| TLT      |                        0 |

### 3. Asset Correlation Matrix (Diversification Check)
| ticker   |   GLD |   NVDA |   QQQ |   SPY |   TLT |
|:---------|------:|-------:|------:|------:|------:|
| GLD      |  1    |   0.3  |  0.38 |  0.4  |  0.12 |
| NVDA     |  0.3  |   1    |  0.72 |  0.7  |  0.01 |
| QQQ      |  0.38 |   0.72 |  1    |  0.94 |  0.07 |
| SPY      |  0.4  |   0.7  |  0.94 |  1    |  0.14 |
| TLT      |  0.12 |   0.01 |  0.07 |  0.14 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
