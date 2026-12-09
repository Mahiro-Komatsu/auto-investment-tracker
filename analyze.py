import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize

DB_PATH = "market_data.db"

def compute_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window=period).mean()
    loss = (-delta.clip(upper=0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def optimize_portfolio(daily_returns):
    n = len(daily_returns.columns)
    mean_ret = daily_returns.mean() * 252
    cov_mat = daily_returns.cov() * 252

    def neg_sharpe(weights):
        p_ret = np.sum(mean_ret * weights)
        p_vol = np.sqrt(np.dot(weights.T, np.dot(cov_mat, weights)))
        return -p_ret / p_vol if p_vol > 0 else 0

    constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1})
    bounds = tuple((0, 0.50) for _ in range(n))  # 1銘柄最大50%に制限して分散を確保
    init_guess = np.array([1 / n] * n)

    res = minimize(neg_sharpe, init_guess, method='SLSQP', bounds=bounds, constraints=constraints)
    opt_weights = res.x
    opt_ret = np.sum(mean_ret * opt_weights) * 100
    opt_vol = np.sqrt(np.dot(opt_weights.T, np.dot(cov_mat, opt_weights))) * 100
    opt_sharpe = opt_ret / opt_vol if opt_vol > 0 else 0

    df_weights = pd.DataFrame({
        "Ticker": daily_returns.columns,
        "Recommended Weight (%)": np.round(opt_weights * 100, 1)
    }).sort_values(by="Recommended Weight (%)", ascending=False)

    return df_weights, round(opt_ret, 2), round(opt_vol, 2), round(opt_sharpe, 2)

def run_analysis():
    conn = sqlite3.connect(DB_PATH)

    summary_query = """
    SELECT 
        t.ticker,
        t.name,
        t.asset_class,
        COUNT(p.date) AS days
    FROM tickers t
    JOIN daily_prices p ON t.ticker = p.ticker
    GROUP BY t.ticker, t.name, t.asset_class;
    """
    df_meta = pd.read_sql_query(summary_query, conn)

    ts_query = """
    SELECT date, ticker, close
    FROM daily_prices
    ORDER BY date ASC;
    """
    df_ts = pd.read_sql_query(ts_query, conn)
    conn.close()

    df_pivot = df_ts.pivot(index="date", columns="ticker", values="close")
    daily_returns = df_pivot.pct_change().dropna()

    # 1. リスク・リターン & テクニカル買い時シグナル計算
    metrics = []
    for ticker in df_pivot.columns:
        prices = df_pivot[ticker]
        latest_price = prices.iloc[-1]
        cum_return = (latest_price / prices.iloc[0] - 1) * 100
        ann_vol = daily_returns[ticker].std() * np.sqrt(252) * 100
        ann_ret = daily_returns[ticker].mean() * 252 * 100
        sharpe = ann_ret / ann_vol if ann_vol != 0 else 0

        rolling_max = prices.cummax()
        max_dd = ((prices / rolling_max - 1) * 100).min()

        # テクニカル指標（50日移動平均 & 14日RSI）
        sma_50 = prices.rolling(window=50).mean().iloc[-1]
        rsi_14 = compute_rsi(prices, 14).iloc[-1]
        trend = "Uptrend (>SMA50)" if latest_price > sma_50 else "Downtrend (<SMA50)"

        if rsi_14 <= 35:
            signal = "BUY (Oversold)"
        elif rsi_14 >= 68:
            signal = "CAUTION (Overbought)"
        elif latest_price > sma_50:
            signal = "HOLD / ACCUMULATE"
        else:
            signal = "WAIT (Weak Trend)"

        metrics.append({
            "ticker": ticker,
            "Latest ($)": round(latest_price, 2),
            "Return (%)": round(cum_return, 2),
            "Volatility (%)": round(ann_vol, 2),
            "Sharpe": round(sharpe, 2),
            "Max DD (%)": round(max_dd, 2),
            "RSI (14d)": round(rsi_14, 1),
            "Trend": trend,
            "Action Signal": signal
        })

    df_metrics = pd.DataFrame(metrics)
    df_full = pd.merge(df_meta[["ticker", "asset_class"]], df_metrics, on="ticker")
    df_full = df_full.sort_values(by="Sharpe", ascending=False)

    # 2. 最適ポートフォリオ比率の計算
    df_weights, opt_ret, opt_vol, opt_sharpe = optimize_portfolio(daily_returns)
    corr_matrix = daily_returns.corr().round(2)
    latest_day = df_ts["date"].max()

    print("=== 1. Investment Signals & Risk-Return Analysis ===")
    print(df_full.to_string(index=False))
    print(f"\n=== 2. Optimal Portfolio Allocation (Expected Return: {opt_ret}%, Risk: {opt_vol}%, Sharpe: {opt_sharpe}) ===")
    print(df_weights.to_string(index=False))

    # 3. 3パネル構成の可視化（左：累積リターン、中央：リスクvsリターン、右：推奨配分円グラフ）
    df_cum_curves = (df_pivot / df_pivot.iloc[0] - 1) * 100
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(17, 5), gridspec_kw={'width_ratios': [2, 1.2, 1]})

    for col in df_cum_curves.columns:
        ax1.plot(pd.to_datetime(df_cum_curves.index), df_cum_curves[col], label=col, linewidth=1.8)
    ax1.set_title(f"Cumulative Return (%) - As of {latest_day}")
    ax1.set_ylabel("Cumulative Return (%)")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    for _, row in df_full.iterrows():
        ax2.scatter(row["Volatility (%)"], row["Return (%)"], s=110)
        ax2.annotate(
            f"{row['ticker']} (SR:{row['Sharpe']})",
            (row["Volatility (%)"], row["Return (%)"]),
            textcoords="offset points", xytext=(5, 4), fontsize=8.5, fontweight="bold"
        )
    ax2.set_title("Risk vs. Return Efficiency")
    ax2.set_xlabel("Annualized Risk (%)")
    ax2.set_ylabel("Total Return (%)")
    ax2.grid(True, alpha=0.3)

    active_w = df_weights[df_weights["Recommended Weight (%)"] > 0]
    ax3.pie(
        active_w["Recommended Weight (%)"],
        labels=active_w["Ticker"],
        autopct="%1.1f%%",
        startangle=140
    )
    ax3.set_title(f"Optimal Allocation\n(Max Sharpe: {opt_sharpe})")

    plt.tight_layout()
    plt.savefig("performance.png")

    # 4. GitHub READMEの自動更新
    readme_text = f"""# Automated Investment Performance & Decision Tracker

An end-to-end quantitative investment pipeline powered by **Python, SQLite, SQL, and GitHub Actions**. It automatically collects daily prices, computes risk-return metrics, generates technical buy/wait signals, and optimizes portfolio weights.

## Latest Investment Dashboard (Updated: {latest_day})

### 1. Asset Signals & Risk-Return Metrics (Ranked by Sharpe Ratio)
{df_full.to_markdown(index=False)}

### 2. Optimal Portfolio Allocation (Mean-Variance Optimization)
* **Expected Annual Return:** `{opt_ret}%` | **Annualized Volatility:** `{opt_vol}%` | **Portfolio Sharpe Ratio:** `{opt_sharpe}`

{df_weights.to_markdown(index=False)}

### 3. Asset Correlation Matrix (Diversification Check)
{corr_matrix.to_markdown()}

### 4. Performance, Efficiency & Optimal Allocation Chart
![Performance Chart](performance.png)
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_text)

if __name__ == "__main__":
    run_analysis()