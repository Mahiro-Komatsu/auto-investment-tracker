# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: 2026-12-10)

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
| ticker   | asset_class        |   Latest ($) |   Return (%) |   Volatility (%) |   Sharpe |   Max DD (%) |   RSI (14d) | Trend              | Action Signal     |
|:---------|:-------------------|-------------:|-------------:|-----------------:|---------:|-------------:|------------:|:-------------------|:------------------|
| SPY      | US Equity          |       703.5  |         4.11 |            15.38 |     0.34 |       -11.46 |        45.2 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| QQQ      | Tech Equity        |       632.6  |         1.68 |            23.96 |     0.19 |       -19.9  |        46.9 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| TLT      | Bond               |        81.55 |        -3.29 |            10.05 |    -0.28 |       -12.47 |        58   | Uptrend (>SMA50)   | HOLD / ACCUMULATE |
| GLD      | Commodity          |       338.14 |       -12.72 |            30.05 |    -0.3  |       -34.89 |        51.8 | Downtrend (<SMA50) | WAIT (Weak Trend) |
| NVDA     | AI / Semiconductor |       125.57 |       -31.85 |            53.41 |    -0.46 |       -47.53 |        41.6 | Downtrend (<SMA50) | WAIT (Weak Trend) |

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `4.87%` | **Annualized Volatility:** `19.39%` | **Portfolio Sharpe Ratio:** `0.25`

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
| NVDA     |  0.3  |   1    |  0.72 |  0.7  |  0.02 |
| QQQ      |  0.38 |   0.72 |  1    |  0.94 |  0.08 |
| SPY      |  0.41 |   0.7  |  0.94 |  1    |  0.14 |
| TLT      |  0.12 |   0.02 |  0.08 |  0.14 |  1    |

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
