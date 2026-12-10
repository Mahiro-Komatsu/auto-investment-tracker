# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-09)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |       724.75 |         7.25 |            15.13 |     0.54 |       -11.46 |        47.8 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |       653.69 |         5.07 |            23.79 |     0.33 |       -19.9  |        48.5 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| GLD      | Commodity          |       352.71 |        -8.95 |            29.83 |    -0.17 |       -34.89 |        57.6 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |        81.07 |        -3.85 |            10.05 |    -0.34 |       -12.47 |        56   | Uptrend (>SMA50)   | HOLD / ACCUMULATE |
| NVDA     | AI / Semiconductor |       132.82 |       -27.91 |            53.24 |    -0.36 |       -47.53 |        42.4 | Downtrend (<SMA50) | WAIT (Weak Trend) |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `7.98%` | **Annualized Volatility:** `19.17%` | **Portfolio Sharpe Ratio:** `0.42`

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
| GLD      |  1    |   0.29 |  0.37 |  0.39 |  0.13 |
| NVDA     |  0.29 |   1    |  0.72 |  0.7  |  0.02 |
| QQQ      |  0.37 |   0.72 |  1    |  0.94 |  0.09 |
| SPY      |  0.39 |   0.7  |  0.94 |  1    |  0.16 |
| TLT      |  0.13 |   0.02 |  0.09 |  0.16 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
