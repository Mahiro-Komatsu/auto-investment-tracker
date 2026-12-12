# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-11)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |       705.29 |         4.37 |            15.35 |     0.35 |       -11.46 |        57.3 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |       640.57 |         2.96 |            23.95 |     0.24 |       -19.9  |        59.3 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |        81.78 |        -3.01 |            10.04 |    -0.25 |       -12.47 |        52.5 | Uptrend (>SMA50)   | HOLD / ACCUMULATE |
| GLD      | Commodity          |       340.79 |       -12.03 |            30    |    -0.27 |       -34.89 |        62   | Downtrend (<SMA50) | WAIT (Weak Trend) |
| NVDA     | AI / Semiconductor |       127.53 |       -30.78 |            53.33 |    -0.43 |       -47.53 |        51.1 | Downtrend (<SMA50) | WAIT (Weak Trend) |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `5.6%` | **Annualized Volatility:** `19.36%` | **Portfolio Sharpe Ratio:** `0.29`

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
| GLD      |  1    |   0.3  |  0.38 |  0.41 |  0.13 |
| NVDA     |  0.3  |   1    |  0.72 |  0.7  |  0.02 |
| QQQ      |  0.38 |   0.72 |  1    |  0.94 |  0.08 |
| SPY      |  0.41 |   0.7  |  0.94 |  1    |  0.15 |
| TLT      |  0.13 |   0.02 |  0.08 |  0.15 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
