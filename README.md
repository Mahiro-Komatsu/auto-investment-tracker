# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-15)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |       694.83 |         2.82 |            15.34 |     0.26 |       -11.46 |        35   | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |       632.7  |         1.7  |            23.89 |     0.19 |       -19.9  |        47.9 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |        82.01 |        -2.73 |            10.03 |    -0.22 |       -12.47 |        53.7 | Uptrend (>SMA50)   | HOLD / ACCUMULATE |
| GLD      | Commodity          |       338.85 |       -12.53 |            29.94 |    -0.29 |       -34.89 |        60.2 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| NVDA     | AI / Semiconductor |       121.09 |       -34.28 |            53.23 |    -0.53 |       -49.3  |        21   | Downtrend (<SMA50) | BUY (Oversold)    |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `4.22%` | **Annualized Volatility:** `19.33%` | **Portfolio Sharpe Ratio:** `0.22`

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
| GLD      |  1    |   0.3  |  0.38 |  0.41 |  0.12 |
| NVDA     |  0.3  |   1    |  0.72 |  0.71 |  0.01 |
| QQQ      |  0.38 |   0.72 |  1    |  0.94 |  0.07 |
| SPY      |  0.41 |   0.71 |  0.94 |  1    |  0.14 |
| TLT      |  0.12 |   0.01 |  0.07 |  0.14 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
