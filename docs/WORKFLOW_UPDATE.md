# ワークフロー更新（手動適用）

GitHub Appに workflows 権限がないため、`.github/workflows/daily_update.yml` はこのPRでは更新できなかった。
リポジトリ所有者が下記内容で同ファイルを置き換えると、月次更新＋テスト実行になる。

```yaml
name: Monthly Investment Report (v2)

on:
  schedule:
    - cron: '0 22 1 * *'   # monthly, 1st day 22:00 UTC
  workflow_dispatch:
  push:
    paths:
      - 'investment/**'
      - 'tests/**'
      - 'config.yaml'
      - 'analyze.py'
      - 'fetch_data.py'

permissions:
  contents: write

jobs:
  test-and-update:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run tests
        run: python -m pytest -q

      - name: Fetch monthly data (JPY) and regenerate report
        if: github.event_name != 'push'
        run: |
          python fetch_data.py
          python analyze.py

      - name: Commit updated report (text data only, no binary DB)
        if: github.event_name != 'push'
        run: |
          git config --local user.email "github-actions[bot]@users.noreply.github.com"
          git config --local user.name "github-actions[bot]"
          git add data/monthly_prices_jpy.csv README.md performance.png
          git commit -m "Monthly v2 investment report update" || echo "No changes to commit"
          git push
```
