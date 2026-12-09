"""v2 report generator: policy portfolios, accumulation simulation,
crash scenarios, rebalancing check, and the monthly decision.

No market-timing signals. The output answers: keep contributing?
rebalance due? what do long-horizon outcomes look like?
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from investment.config import load_config
from investment.data import monthly_returns, validate_prices
from investment.decisions import monthly_decision
from investment.metrics import portfolio_returns, summary_table
from investment.simulation import (accumulate, block_bootstrap_paths,
                                   crash_scenarios, historical_rolling,
                                   monte_carlo, rebalance_backtest)

DATA = Path("data/monthly_prices_jpy.csv")


def yen(x: float) -> str:
    return f"{x:,.0f}円"


def pct(x: float) -> str:
    return "—" if pd.isna(x) else f"{x * 100:.1f}%"


def main() -> None:
    cfg = load_config()
    if not DATA.exists():
        raise SystemExit("data/monthly_prices_jpy.csv がありません。先に python fetch_data.py を実行してください。")
    prices = pd.read_csv(DATA, parse_dates=["date"], index_col="date")
    warnings = validate_prices(prices)
    expense = {k: v["expense_ratio_annual"] for k, v in cfg["buckets"].items()}
    returns = monthly_returns(prices, expense)
    contribution = cfg["monthly_contribution_jpy"]
    rf = cfg["risk_free_rate_annual"]
    labels = {k: v["label"] for k, v in cfg["buckets"].items()}

    # --- bucket metrics ---
    summary = summary_table(returns, rf)
    bucket_rows = []
    for name, row in summary.iterrows():
        bucket_rows.append({
            "資産": labels.get(name, name),
            "期間": f"{row['start'].date()}〜{row['end'].date()}",
            "年率リターン": pct(row["cagr"]),
            "リスク(年率)": pct(row["volatility"]),
            "シャープ": f"{row['sharpe']:.2f}",
            "最大下落": pct(row["max_drawdown"]),
            "10年保有・中央値(年率)": pct(row["median_10y_annualized"]),
            "10年保有・最悪(年率)": pct(row["worst_10y_annualized"]),
        })
    bucket_table = pd.DataFrame(bucket_rows).to_markdown(index=False)

    # --- policy portfolios ---
    policy_rets: dict[str, pd.Series] = {}
    policy_rows = []
    for key, policy in cfg["policy_portfolios"].items():
        pr = portfolio_returns(returns, policy["weights"])
        policy_rets[key] = pr
        s = summary_table(pr.to_frame("p"), rf).iloc[0]
        alloc = " / ".join(f"{labels[k]} {w:.0%}" for k, w in policy["weights"].items())
        policy_rows.append({
            "方針": policy["label"], "配分": alloc,
            "検証期間": f"{s['start'].date()}〜{s['end'].date()}",
            "年率": pct(s["cagr"]), "リスク": pct(s["volatility"]),
            "最大下落": pct(s["max_drawdown"]),
        })
    policy_table = pd.DataFrame(policy_rows).to_markdown(index=False)

    # --- Monte Carlo (block bootstrap) per policy ---
    sim_cfg = cfg["simulation"]
    mc_tables = {}
    for key, pr in policy_rets.items():
        mc = monte_carlo(pr, contribution, sim_cfg["years"],
                         paths=sim_cfg["paths"], block_months=sim_cfg["block_months"],
                         seed=sim_cfg["seed"])
        mc_tables[key] = mc
    mc_rows = []
    for years in sim_cfg["years"]:
        row = {"積立期間": f"{years}年", "元本": yen(contribution * years * 12)}
        for key, policy in cfg["policy_portfolios"].items():
            m = mc_tables[key].loc[years]
            row[policy["label"]] = (f"中央値 {yen(m['median'])}"
                                    f"（下位10% {yen(m['p10'])} / 上位10% {yen(m['p90'])}、"
                                    f"元本割れ確率 {m['prob_below_contributions']:.0%}）")
        mc_rows.append(row)
    mc_table = pd.DataFrame(mc_rows).to_markdown(index=False)

    # --- historical rolling (balanced, 20y if possible) ---
    hist_lines = []
    for years in (10, 20):
        hist = historical_rolling(policy_rets["balanced"], contribution, years)
        if len(hist):
            hist_lines.append(
                f"- バランス型・{years}年積立（開始月 {len(hist)}通り）: "
                f"中央値 {yen(hist['final'].median())} / 最悪 {yen(hist['final'].min())} / "
                f"元本 {yen(contribution * years * 12)}")
    hist_text = "\n".join(hist_lines) or "- 履歴が不足しています"

    # --- crash scenarios ---
    crash = crash_scenarios(
        contribution, years=40,
        assumed_annual_return=sim_cfg["assumed_annual_return_for_crash_illustration"])
    crash_rows = [{"シナリオ": r["scenario"], "時期": r["timing"],
                   "40年後": yen(r["final"]), "元本": yen(r["contributions"])}
                  for _, r in crash.iterrows()]
    crash_table = pd.DataFrame(crash_rows).to_markdown(index=False)

    # --- rebalancing backtest (balanced) ---
    rb = rebalance_backtest(returns, cfg["policy_portfolios"]["balanced"]["weights"],
                            contribution,
                            band_pp=cfg["rebalancing"]["band_percentage_points"],
                            cost_rate=cfg["transaction_cost_rate"] + cfg["fx_cost_rate"])
    rb_rows = [{"方式": {"none": "リバランスなし", "annual": "年1回",
                          "band": f"{cfg['rebalancing']['band_percentage_points']:.0f}pt乖離時"}[k],
                "最終残高": yen(r["final"]), "回数": int(r["rebalances"]),
                "コスト": yen(r["costs_paid"])} for k, r in rb.iterrows()]
    rb_table = pd.DataFrame(rb_rows).to_markdown(index=False)

    # --- correlation (core buckets, common sample) ---
    core = [k for k, v in cfg["buckets"].items() if v["role"] == "core"]
    corr = returns[core].dropna().corr().round(2)
    corr.index = [labels[c] for c in corr.index]
    corr.columns = [labels[c] for c in corr.columns]
    corr_table = corr.to_markdown()

    decision = monthly_decision(cfg)
    decision_lines = "\n".join(f"- {a}" for a in decision["actions"])
    if decision["flags"]:
        decision_lines += "\n" + "\n".join(f"- ⚠️ {f}" for f in decision["flags"])

    # --- charts ---
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    months40 = 40 * 12
    sampled = block_bootstrap_paths(policy_rets["balanced"], months40,
                                    paths=500, block_months=sim_cfg["block_months"],
                                    seed=sim_cfg["seed"])
    paths_bal = np.array([accumulate(sampled[i], contribution) for i in range(500)])
    x = np.arange(1, months40 + 1) / 12
    for q, style in ((10, "--"), (50, "-"), (90, "--")):
        axes[0].plot(x, np.percentile(paths_bal, q, axis=0) / 1e4,
                     linestyle=style, label=f"p{q}")
    axes[0].plot(x, contribution * np.arange(1, months40 + 1) / 1e4,
                 color="gray", label="contributions")
    axes[0].set_title("Balanced: balance fan (10k JPY)")
    axes[0].set_xlabel("Years"); axes[0].legend(); axes[0].grid(alpha=0.3)
    for key, pr in policy_rets.items():
        curve = (1 + pr).cumprod()
        axes[1].plot(curve.index, curve / curve.cummax() - 1,
                     label=key)
    axes[1].set_title("Drawdown by policy"); axes[1].legend(); axes[1].grid(alpha=0.3)
    alloc = pd.DataFrame({k: v["weights"]
                          for k, v in cfg["policy_portfolios"].items()}).fillna(0)
    alloc.T.plot(kind="bar", stacked=True, ax=axes[2])
    axes[2].set_title("Policy allocation"); axes[2].legend(fontsize=7)
    plt.tight_layout()
    plt.savefig("performance.png", dpi=110)
    plt.close(fig)

    latest = prices.index.max().date()
    warn_text = "\n".join(f"- {w}" for w in warnings) or "- なし"
    readme = f"""# 生涯投資意思決定システム v2（auto-investment-tracker）

月{contribution:,}円の積立を、相場の当てっこではなく**配分・継続・検証**で支えるための仕組み。
v1のRSI/移動平均シグナルと平均分散の「最適配分」は廃止した（短期データへの過剰適合のため）。

- データ: 月次・配当調整済み価格を円換算（USD資産 × ドル円）。最終月: {latest}（当月分は未確定のため除外）
- 対象は実際に買える商品への対応付け（config.yaml）。全世界株式が核、米国・日本株式は重なるため参考扱い
- 個別株は全体の{cfg['study_frame']['max_weight_of_total']:.0%}までの「勉強枠」として核とは分離（docs/STUDY_FRAME.md）

## 今月の判断

{decision_lines}

原則: 積立は止めない。動くのは、配分が{cfg['rebalancing']['band_percentage_points']:.0f}pt以上ずれたときと年次レビューだけ。

## 方針ポートフォリオ（円建て・信託報酬控除後）

{policy_table}

## 資産別（円建て・信託報酬控除後）

{bucket_table}

## 積立シミュレーション（月{contribution:,}円、ブロックブートストラップ）

過去の月次リターンを12か月ブロックで再抽出。将来の保証ではない。

{mc_table}

### 実際の履歴で積み立てたら（バランス型）

{hist_text}

## 暴落シナリオ（年率{sim_cfg['assumed_annual_return_for_crash_illustration']:.0%}前提の例示、積立継続）

{crash_table}

読み方: 序盤の暴落は積立額が小さいうちに安く買えるため影響が小さく、終盤の暴落が最も効く。
だから年齢とともに保守型へ寄せる判断材料になる。

## リバランス検証（バランス型、コスト込み）

{rb_table}

## 相関（核資産）

{corr_table}

## チャート

![Performance](performance.png)

## 前提と限界

- 代理ETF（VT/AGG/GLD等）の円換算リターンであり、実際に買う投資信託とは信託報酬・税制・為替ヘッジでずれる
- NISAは非課税としてモデル化。課税口座では利益に{cfg['tax']['taxable_rate']:.3%}の税がかかる分だけ不利
- 信託報酬・取引コスト・為替コストはconfig.yamlの仮定値。実績ではない
- ブートストラップは過去の分布が将来も続く前提。制度変更・戦争・長期停滞は織り込めない
- 全世界株式の履歴は2008年からで、円安と米国株高の時期に偏る。シミュレーション中央値は楽観側に出やすい
- 現金枠の代理BILはドル建て短期国債のため円換算では為替で振れる。実際の円預金とは違う
- データ品質警告:
{warn_text}

## 使い方（月1回、5分）

1. `python fetch_data.py && python analyze.py`（GitHub Actionsが月次で自動実行）
2. 「今月の判断」を読む。原則は積立継続
3. 実際に買ったら `data/decision_journal.csv` に理由と見直し日を記録する（docs/DECISION_JOURNAL.md）
4. 年1回、配分方針と積立額そのものを見直す

## v1からの移行

- fetch_data.py / analyze.py はv2に置換。market_data.db と旧シグナルは参照用に残置し、更新しない
- 設定はすべて config.yaml。積立額・配分・コスト仮定はここだけ変える
"""
    Path("README.md").write_text(readme, encoding="utf-8")
    print(f"README updated. Latest data month: {latest}")
    print(decision_lines)


if __name__ == "__main__":
    main()
