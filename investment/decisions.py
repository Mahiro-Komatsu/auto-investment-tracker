from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

JOURNAL_FIELDS = ["date", "action", "amount_jpy", "reason",
                  "expected_outcome", "review_date", "review_result"]


def allocation_drift(current_values: dict[str, float],
                     target_weights: dict[str, float]) -> dict[str, float]:
    """Current minus target weight, in percentage points."""
    total = sum(current_values.values())
    if total <= 0:
        raise ValueError("total value must be positive")
    keys = set(current_values) | set(target_weights)
    return {k: (current_values.get(k, 0.0) / total - target_weights.get(k, 0.0)) * 100
            for k in sorted(keys)}


def monthly_decision(cfg: dict, current_values: dict[str, float] | None = None,
                     target_weights: dict[str, float] | None = None,
                     today: date | None = None) -> dict:
    """The core decision rule. Default: keep contributing.
    Market timing signals (RSI etc.) are deliberately not inputs."""
    today = today or date.today()
    actions = ["積立を継続する（市場タイミングでは止めない）"]
    flags: list[str] = []
    drift = None
    if current_values and target_weights:
        drift = allocation_drift(current_values, target_weights)
        band = cfg["rebalancing"]["band_percentage_points"]
        worst = max(drift, key=lambda k: abs(drift[k]))
        if abs(drift[worst]) >= band:
            actions.append(
                f"リバランス検討: {worst} が目標から {drift[worst]:+.1f}pt 乖離"
                f"（バンド {band}pt）")
    if today.month == cfg["rebalancing"]["review_month"]:
        actions.append("年次レビュー月: 配分・積立額・生活防衛資金を確認する")
    ui = cfg.get("user_inputs", {})
    ef = ui.get("emergency_fund_months")
    if ef is not None and ef < 3:
        flags.append(f"生活防衛資金が{ef}か月分。投資増額より先に3〜6か月分を確保")
    income, essential = ui.get("monthly_income_jpy"), ui.get("monthly_essential_spending_jpy")
    if income is not None and essential is not None:
        if cfg["monthly_contribution_jpy"] > income - essential:
            flags.append("積立額が収入−必須支出を超えている。無理のない額へ見直す")
    return {"date": today.isoformat(), "actions": actions, "flags": flags, "drift_pp": drift}


def study_frame_score(checks: dict[str, bool], position_weight: float,
                      cap: float = 0.10) -> dict:
    """Individual-stock study frame checklist. Separate from the core.
    checks keys: profitable, positive_fcf, low_debt, understandable_business,
    valuation_reasonable, exit_rule_written."""
    required = ["profitable", "positive_fcf", "low_debt",
                "understandable_business", "valuation_reasonable", "exit_rule_written"]
    passed = [k for k in required if checks.get(k)]
    within_cap = position_weight <= cap
    return {
        "score": len(passed),
        "max_score": len(required),
        "missing": [k for k in required if k not in passed],
        "within_cap": within_cap,
        "allowed": len(passed) == len(required) and within_cap,
    }


def append_journal(path: str | Path, entry: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    row = {k: entry.get(k, "") for k in JOURNAL_FIELDS}
    if not row["date"]:
        row["date"] = date.today().isoformat()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=JOURNAL_FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow(row)
