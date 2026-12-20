# 利用者の補助機能の配線（第四十二陣）

> 目的: エージェント向けの未配線の検査 8 件を、配信 op から呼べるようにする。利用者は、操作の対象の範囲・役割の名前・道具の引数の数・記憶のキー・結果の形式・完了の割合・誤りの種類・計画の題名を、誤りの説明付きで確かめられる。
> 状態: 実装済み（配線・登録・試験まで）
> 最終確認日: 2026-12-20

## 対象の検査と op 名

| 検査 | 引数 | op 名 |
| --- | --- | --- |
| neo_agent_scope_check | target（str）, allowed（list） | utility_agent_scope_check_op |
| neo_agent_role_name_check | name（str） | utility_agent_role_name_check_op |
| neo_agent_tool_arg_count_check | count, limit（int） | utility_agent_tool_arg_count_check_op |
| neo_agent_memory_key_check | key（str） | utility_agent_memory_key_check_op |
| neo_agent_result_format_check | fmt（str） | utility_agent_result_format_check_op |
| neo_agent_done_ratio_check | done, total（int） | utility_agent_done_ratio_check_op |
| neo_agent_error_check | kind（str） | utility_agent_error_check_op |
| neo_agent_plan_title_check | title（str） | utility_agent_plan_title_check_op |

## 配線の形

- wire_*.py は run(params) を持ち、params の欠けや型の誤りは ValueError か TypeError にする。
- assist_ops31 に 8 件を登録し、serve_main の配信 op に加える。
- 学習の状態と既存の上限は変えない。

## 候補表

| ID | 順番 | 見積もり行 | 内容 | 設計書 |
| --- | --- | --- | --- | --- |
| W137 | 402 | 90 | エージェントの操作の対象の範囲の検査（neo_agent_scope_check）の配線 | user-utilities-33.md |
| W138 | 402 | 90 | エージェントの役割の名前の検査（neo_agent_role_name_check）の配線 | user-utilities-33.md |
| W139 | 402 | 90 | エージェントの道具の引数の数の検査（neo_agent_tool_arg_count_check）の配線 | user-utilities-33.md |
| W140 | 402 | 90 | エージェントの記憶のキーの検査（neo_agent_memory_key_check）の配線 | user-utilities-33.md |
| W141 | 402 | 90 | エージェントの結果の形式の検査（neo_agent_result_format_check）の配線 | user-utilities-33.md |
| W142 | 402 | 90 | エージェントの完了の割合の検査（neo_agent_done_ratio_check）の配線 | user-utilities-33.md |
| W143 | 402 | 90 | エージェントの誤りの種類の検査（neo_agent_error_check）の配線 | user-utilities-33.md |
| W144 | 402 | 90 | エージェントの計画の題名の検査（neo_agent_plan_title_check）の配線 | user-utilities-33.md |
