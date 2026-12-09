import numpy as np
import pandas as pd
import pytest

from investment.config import load_config, validate_config
from investment.data import monthly_returns, to_jpy, validate_prices
from investment.decisions import (allocation_drift, append_journal,
                                  monthly_decision, study_frame_score)
from investment.metrics import cagr, max_drawdown, portfolio_returns, sharpe
from investment.simulation import (accumulate, block_bootstrap_paths,
                                   crash_scenarios, monte_carlo,
                                   rebalance_backtest)

IDX = pd.date_range("2020-01-01", periods=36, freq="MS")


def test_config_valid():
    cfg = load_config()
    assert cfg["monthly_contribution_jpy"] == 30000
    bad = load_config()
    bad["policy_portfolios"]["growth"]["weights"] = {"global_equity": 0.5}
    with pytest.raises(ValueError):
        validate_config(bad)


def test_jpy_conversion_no_lookahead():
    prices = pd.DataFrame({"a": [10.0, 10.0, 10.0]}, index=IDX[:3])
    fx = pd.Series([100.0, np.nan, 120.0], index=IDX[:3])
    jpy = to_jpy(prices, fx)
    assert jpy["a"].tolist() == [1000.0, 1000.0, 1200.0]  # ffill only


def test_data_validation():
    good = pd.DataFrame({"a": [1.0, 2.0]}, index=IDX[:2])
    assert validate_prices(good) == []
    with pytest.raises(ValueError):
        validate_prices(pd.DataFrame({"a": [1.0, -1.0]}, index=IDX[:2]))
    with pytest.raises(ValueError):
        validate_prices(pd.DataFrame({"a": [1.0, 2.0]}, index=[IDX[1], IDX[0]]))


def test_expense_drag():
    prices = pd.DataFrame({"a": [100.0, 100.0]}, index=IDX[:2])
    rets = monthly_returns(prices, {"a": 0.012})
    assert rets["a"].iloc[1] == pytest.approx(-0.001)


def test_metrics_known_values():
    r = pd.Series([0.01] * 12, index=IDX[:12])
    assert cagr(r) == pytest.approx(1.01**12 - 1)
    assert max_drawdown(pd.Series([0.1, -0.5, 0.1])) == pytest.approx(-0.5)
    assert np.isnan(sharpe(pd.Series([0.01] * 12))) or sharpe(pd.Series([0.01]*12)) > 0


def test_simulation_deterministic():
    r = pd.Series(np.random.default_rng(0).normal(0.005, 0.04, 120),
                  index=pd.date_range("2010-01-01", periods=120, freq="MS"))
    a = block_bootstrap_paths(r, 120, 10, seed=42)
    b = block_bootstrap_paths(r, 120, 10, seed=42)
    assert np.array_equal(a, b)
    mc = monte_carlo(r, 30000, [10], paths=50, seed=42)
    assert mc.loc[10, "contributions"] == 30000 * 120
    assert mc.loc[10, "p10"] <= mc.loc[10, "median"] <= mc.loc[10, "p90"]


def test_accumulate_and_crash_timing():
    assert accumulate(np.array([0.0, 0.0]), 100)[-1] == 200
    crash = crash_scenarios(30000, years=40)
    early = crash[(crash.crash == -0.5) & (crash.timing.str.startswith("early"))]["final"].iloc[0]
    late = crash[(crash.crash == -0.5) & (crash.timing.str.startswith("late"))]["final"].iloc[0]
    assert early > late  # continuing contributions cushions early crashes


def test_rebalance_backtest():
    rng = np.random.default_rng(1)
    returns = pd.DataFrame({
        "eq": rng.normal(0.008, 0.05, 120),
        "bd": rng.normal(0.002, 0.01, 120),
    }, index=pd.date_range("2010-01-01", periods=120, freq="MS"))
    rb = rebalance_backtest(returns, {"eq": 0.7, "bd": 0.3}, 30000)
    assert set(rb.index) == {"none", "annual", "band"}
    assert rb.loc["annual", "rebalances"] == 10
    assert (rb["final"] > 0).all()


def test_decision_rules():
    cfg = load_config()
    d = monthly_decision(cfg)
    assert any("積立を継続" in a for a in d["actions"])
    drift = allocation_drift({"eq": 900, "bd": 100}, {"eq": 0.7, "bd": 0.3})
    assert drift["eq"] == pytest.approx(20.0)
    d2 = monthly_decision(cfg, {"global_equity": 950, "bonds": 50},
                          cfg["policy_portfolios"]["balanced"]["weights"])
    assert any("リバランス" in a for a in d2["actions"])


def test_study_frame_and_journal(tmp_path):
    checks = {k: True for k in ["profitable", "positive_fcf", "low_debt",
                                "understandable_business", "valuation_reasonable",
                                "exit_rule_written"]}
    assert study_frame_score(checks, 0.05)["allowed"]
    assert not study_frame_score(checks, 0.20)["allowed"]  # over cap
    path = tmp_path / "journal.csv"
    append_journal(path, {"action": "buy", "amount_jpy": 30000, "reason": "monthly"})
    append_journal(path, {"action": "hold", "reason": "drift small"})
    text = path.read_text(encoding="utf-8")
    assert text.count("monthly") == 1 and "review_date" in text


def test_portfolio_returns_weights():
    returns = pd.DataFrame({"a": [0.10], "b": [0.0]}, index=IDX[:1])
    pr = portfolio_returns(returns, {"a": 0.5, "b": 0.5})
    assert pr.iloc[0] == pytest.approx(0.05)
