# 個別株「勉強枠」ルール

核（インデックス積立）とは完全に分離する。勉強枠は全体の10%まで（config.yaml）。

買う前に全項目を満たすこと（`investment.decisions.study_frame_score`）:

- [ ] profitable: 直近3期黒字
- [ ] positive_fcf: フリーキャッシュフローがプラス
- [ ] low_debt: 有利子負債が過大でない
- [ ] understandable_business: 事業を自分の言葉で説明できる
- [ ] valuation_reasonable: PER/PBR等で割高でない理由を書ける
- [ ] exit_rule_written: 売る条件を買う前に書いた

1つでも欠けたら買わない。判断は必ず decision_journal.csv に残す。
