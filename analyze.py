import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DB_PATH = "market_data.db"

def run_analysis():
    conn = sqlite3.connect(DB_PATH)

    # 1. SQLクエリで基本サマリーを取得
    summary_query = """
    SELECT 
        t.ticker,
        t.name,
        t.asset_class,
        COUNT(p.date) AS days,
        ROUND(MIN(p.close), 2) AS min_close,
        ROUND(MAX(p.close), 2) AS max_close
    FROM tickers t
    JOIN daily_prices p ON t.ticker = p.ticker
    GROUP BY t.ticker, t.name, t.asset_class;
    """
    df_meta = pd.read_sql_query(summary_query, conn)

    # 2. 時系列の終値をSQLで取得
    ts_query = """
    SELECT date, ticker, close
    FROM daily_prices
    ORDER BY date ASC;
    """
    df_ts = pd.read_sql_query(ts_query, conn)
    conn.close()

    df_pivot = df_ts.pivot(index="date", columns="ticker", values="close")
    daily_returns = df_pivot.pct_change().dropna()

    # 3. 金融・統計指標の計算（累積リターン、年率ボラティリティ、シャープレシオ、最大ドローダウン）
    metrics = []
    for ticker in df_pivot.columns:
        cum_return = (df_pivot[ticker].iloc[-1] / df_pivot[ticker].iloc[0] - 1) * 100
        ann_vol = daily_returns[ticker].std() * np.sqrt(252) * 100
        ann_ret = daily_returns[ticker].mean() * 252 * 100
        sharpe = ann_ret / ann_vol if ann_vol != 0 else 0

        # 最大ドローダウン（直近高値からの最大下落率）
        rolling_max = df_pivot[ticker].cummax()
        drawdown = (df_pivot[ticker] / rolling_max - 1) * 100
        max_dd = drawdown.min()

        metrics.append({
            "ticker": ticker,
            "Total Return (%)": round(cum_return, 2),
            "Volatility (%)": round(ann_vol, 2),
            "Sharpe Ratio": round(sharpe, 2),
            "Max Drawdown (%)": round(max_dd, 2)
        })

    df_metrics = pd.DataFrame(metrics)
    df_full = pd.merge(df_meta[["ticker", "asset_class"]], df_metrics, on="ticker")
    df_full = df_full.sort_values(by="Sharpe Ratio", ascending=False)

    # 4. 相関係数マトリクスの計算
    corr_matrix = daily_returns.corr().round(2)

    print("=== Risk & Return Analysis (Sorted by Sharpe Ratio) ===")
    print(df_full.to_string(index=False))
    print("\n=== Daily Return Correlation Matrix ===")
    print(corr_matrix)

    # 5. 2段構成のグラフを作成（上：累積リターン推移、下：リスクvsリターン散布図）
    df_cum_curves = (df_pivot / df_pivot.iloc[0] - 1) * 100
    latest_day = df_ts["date"].max()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={'width_ratios': [2, 1]})

    # 左グラフ：累積リターン推移
    for col in df_cum_curves.columns:
        ax1.plot(pd.to_datetime(df_cum_curves.index), df_cum_curves[col], label=col, linewidth=1.8)
    ax1.set_title(f"Cumulative Return (%) - As of {latest_day}")
    ax1.set_ylabel("Cumulative Return (%)")
    ax1.set_xlabel("Date")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 右グラフ：リスク（横軸）vs リターン（縦軸）の効率性マップ
    for _, row in df_full.iterrows():
        ax2.scatter(row["Volatility (%)"], row["Total Return (%)"], s=120)
        ax2.annotate(
            f"{row['ticker']} (SR:{row['Sharpe Ratio']})",
            (row["Volatility (%)"], row["Total Return (%)"]),
            textcoords="offset points", xytext=(6, 4), fontsize=9, fontweight="bold"
        )
    ax2.set_title("Risk vs. Return Efficiency")
    ax2.set_xlabel("Annualized Volatility / Risk (%)")
    ax2.set_ylabel("Total Return (%)")
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("performance.png")

    # 6. GitHubのREADMEにも最新の分析テーブルを自動埋め込み
    readme_text = f"""# Automated Investment Performance Tracker

An automated ETL & quantitative analysis pipeline that fetches daily prices via `yfinance`, stores them in a relational **SQLite** database (`market_data.db`), and runs **SQL + Python** risk/return analytics daily via **GitHub Actions**.

## Latest Quantitative Analysis (Updated: {latest_day})

### 1. Risk & Return Metrics (Ranked by Sharpe Ratio)
{df_full.to_markdown(index=False)}

### 2. Asset Correlation Matrix (Diversification Check)
{corr_matrix.to_markdown()}

### 3. Performance & Risk-Return Visualization
![Performance Chart](performance.png)
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_text)

if __name__ == "__main__":
    run_analysis()