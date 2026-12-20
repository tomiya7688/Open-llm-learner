# 利用者の補助機能の配線（第四十四陣）

> 目的: エージェント向けの未配線の検査 8 件を、配信 op から呼べるようにする。利用者は、手順の数・手順の状態・道具の名前・記憶の件数・記憶の範囲・範囲の一覧・操作の確認・評価の選択数を、誤りの説明付きで確かめられる。
> 状態: 設計中（配線の実装中）
> 最終確認日: 2026-12-20

## 対象の検査と op 名

| 検査 | 引数 | op 名 |
| --- | --- | --- |
| neo_agent_step_check | count, limit（int） | utility_agent_step_check_op |
| neo_agent_step_state_check | state（str） | utility_agent_step_state_check_op |
| neo_agent_tool_name_check | name（str） | utility_agent_tool_name_check_op |
| neo_agent_memory_check | count, limit（int） | utility_agent_memory_check_op |
| neo_agent_memory_scope_check | scope（str） | utility_agent_memory_scope_check_op |
| neo_agent_scope_list_check | scopes（list） | utility_agent_scope_list_check_op |
| neo_action_confirm_check | action（str） | utility_action_confirm_check_op |
| neo_bench_pick_check | count（int） | utility_bench_pick_check_op |

## 配線の形

- wire_*.py は run(params) を持ち、params の欠けや型の誤りは ValueError か TypeError にする。
- assist_ops33 に 8 件を登録し、serve_main の配信 op に加える。
- 学習の状態と既存の上限は変えない。

## 候補表

| ID | 順番 | 見積もり行 | 内容 | 設計書 |
| --- | --- | --- | --- | --- |
| W153 | 404 | 90 | エージェントの手順数の上限の検査（neo_agent_step_check）の配線 | user-utilities-35.md |
| W154 | 404 | 90 | エージェントの手順の状態の検査（neo_agent_step_state_check）の配線 | user-utilities-35.md |
| W155 | 404 | 90 | エージェントの道具の名前の検査（neo_agent_tool_name_check）の配線 | user-utilities-35.md |
| W156 | 404 | 90 | エージェントの記憶件数の上限の検査（neo_agent_memory_check）の配線 | user-utilities-35.md |
| W157 | 404 | 90 | エージェントの記憶の範囲の検査（neo_agent_memory_scope_check）の配線 | user-utilities-35.md |
| W158 | 404 | 90 | エージェントの範囲の一覧の検査（neo_agent_scope_list_check）の配線 | user-utilities-35.md |
| W159 | 404 | 90 | 利用者の操作の確認の検査（neo_action_confirm_check）の配線 | user-utilities-35.md |
| W160 | 404 | 90 | 評価の選択数の検査（neo_bench_pick_check）の配線 | user-utilities-35.md |
