# 判断ログの使い方

買った・売った・あえて何もしなかった、を `data/decision_journal.csv` に1行残す。
目的は反省ではなく、**自分の判断の質を後で検証できるようにすること**。

| 列 | 書くこと |
|---|---|
| date | 判断した日 |
| action | buy / sell / rebalance / hold |
| amount_jpy | 金額 |
| reason | なぜそうしたか（相場観ではなくルールとの関係で書く） |
| expected_outcome | 何が起きると考えたか |
| review_date | 見直す日（例: 1年後） |
| review_result | 見直し日に、予想と実際を書く |

コードから追記する場合:

```python
from investment.decisions import append_journal
append_journal("data/decision_journal.csv", {
    "action": "buy", "amount_jpy": 30000,
    "reason": "月次積立（バランス型）",
    "expected_outcome": "配分を目標に近づける",
    "review_date": "2027-12-01",
})
```
