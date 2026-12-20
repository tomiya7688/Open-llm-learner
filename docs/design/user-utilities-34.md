# 利用者の補助機能の配線（第四十三陣）

> 目的: エージェント向けの未配線の検査 8 件を、配信 op から呼べるようにする。利用者は、手順の名前・手順の順序・再開の位置・再試行の回数・予算の金額・費用の上限・確認の要否・出力の大きさを、誤りの説明付きで確かめられる。
> 状態: 実装済み（配線・登録・試験まで）
> 最終確認日: 2026-12-20

## 対象の検査と op 名

| 検査 | 引数 | op 名 |
| --- | --- | --- |
| neo_agent_step_name_check | name（str） | utility_agent_step_name_check_op |
| neo_agent_step_order_check | orders（list） | utility_agent_step_order_check_op |
| neo_agent_resume_check | stage, total（int） | utility_agent_resume_check_op |
| neo_agent_retry_count_check | count | utility_agent_retry_count_check_op |
| neo_agent_budget_money_check | value | utility_agent_budget_money_check_op |
| neo_agent_cost_guard_check | cost, limit（float） | utility_agent_cost_guard_check_op |
| neo_agent_confirm_needed_check | irreversible, approved（bool） | utility_agent_confirm_needed_check_op |
| neo_agent_output_size_check | text（str） | utility_agent_output_size_check_op |

## 配線の形

- wire_*.py は run(params) を持ち、params の欠けや型の誤りは ValueError か TypeError にする。
- assist_ops32 に 8 件を登録し、serve_main の配信 op に加える。
- 学習の状態と既存の上限は変えない。

## 候補表

| ID | 順番 | 見積もり行 | 内容 | 設計書 |
| --- | --- | --- | --- | --- |
| W145 | 403 | 90 | エージェントの手順の名前の検査（neo_agent_step_name_check）の配線 | user-utilities-34.md |
| W146 | 403 | 90 | エージェントの手順の順序の検査（neo_agent_step_order_check）の配線 | user-utilities-34.md |
| W147 | 403 | 90 | エージェントの再開の位置の検査（neo_agent_resume_check）の配線 | user-utilities-34.md |
| W148 | 403 | 90 | エージェントの再試行の回数の検査（neo_agent_retry_count_check）の配線 | user-utilities-34.md |
| W149 | 403 | 90 | エージェントの予算の金額の検査（neo_agent_budget_money_check）の配線 | user-utilities-34.md |
| W150 | 403 | 90 | エージェントの費用の上限の検査（neo_agent_cost_guard_check）の配線 | user-utilities-34.md |
| W151 | 403 | 90 | エージェントの確認の要否の検査（neo_agent_confirm_needed_check）の配線 | user-utilities-34.md |
| W152 | 403 | 90 | エージェントの出力の大きさの検査（neo_agent_output_size_check）の配線 | user-utilities-34.md |
