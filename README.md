# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-08)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |       724.36 |         7.19 |            15.16 |     0.54 |       -11.46 |        46.8 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |       649.73 |         4.44 |            23.83 |     0.3  |       -19.9  |        48.1 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| GLD      | Commodity          |       344.61 |       -11.05 |            29.79 |    -0.25 |       -34.89 |        45   | Downtrend (<SMA50) | WAIT (Weak Trend) |
| NVDA     | AI / Semiconductor |       129.86 |       -29.52 |            53.29 |    -0.41 |       -47.53 |        39.3 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |        80.38 |        -4.67 |            10.03 |    -0.43 |       -12.47 |        55.9 | Uptrend (>SMA50)   | HOLD / ACCUMULATE |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `7.68%` | **Annualized Volatility:** `19.21%` | **Portfolio Sharpe Ratio:** `0.4`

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
| GLD      |  1    |   0.28 |  0.37 |  0.39 |  0.13 |
| NVDA     |  0.28 |   1    |  0.72 |  0.7  |  0.02 |
| QQQ      |  0.37 |   0.72 |  1    |  0.94 |  0.08 |
| SPY      |  0.39 |   0.7  |  0.94 |  1    |  0.16 |
| TLT      |  0.13 |   0.02 |  0.08 |  0.16 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
