from __future__ import annotations

from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_config(path: str | Path = DEFAULT_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    validate_config(cfg)
    return cfg


def validate_config(cfg: dict) -> None:
    if cfg["monthly_contribution_jpy"] <= 0:
        raise ValueError("monthly_contribution_jpy must be positive")
    buckets = cfg["buckets"]
    for name, b in buckets.items():
        if not b.get("ticker"):
            raise ValueError(f"bucket {name} has no ticker")
        if b["expense_ratio_annual"] < 0:
            raise ValueError(f"bucket {name} expense ratio is negative")
    for name, policy in cfg["policy_portfolios"].items():
        weights = policy["weights"]
        unknown = set(weights) - set(buckets)
        if unknown:
            raise ValueError(f"policy {name} uses unknown buckets: {unknown}")
        if any(w < 0 for w in weights.values()):
            raise ValueError(f"policy {name} has a negative weight")
        total = sum(weights.values())
        if abs(total - 1.0) > 1e-9:
            raise ValueError(f"policy {name} weights sum to {total}, not 1.0")
    cap = cfg["study_frame"]["max_weight_of_total"]
    if not 0 <= cap <= 1:
        raise ValueError("study frame cap must be between 0 and 1")
