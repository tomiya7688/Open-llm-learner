# 利用者の補助機能の配線（第四十一陣）

> 目的: エージェント向けの未配線の検査 8 件を、配信 op から呼べるようにする。利用者は学習とエージェントの設定で、一時停止・再試行・記憶の上限・入力と出力の大きさ・引き継ぎの長さ・時間制限の方式・道具の数を、誤りの説明付きで確かめられる。
> 状態: 実装済み（配線・登録・試験まで）
> 最終確認日: 2026-12-20

## 対象の検査と op 名

| 検査 | 引数 | op 名 |
| --- | --- | --- |
| neo_agent_pause_check | reason（str） | utility_agent_pause_check_op |
| neo_agent_retry_check | count, limit（int） | utility_agent_retry_check_op |
| neo_agent_memory_limit_check | count, limit（int） | utility_agent_memory_limit_check_op |
| neo_agent_input_size_check | text（str） | utility_agent_input_size_check_op |
| neo_agent_log_size_check | lines, limit（int） | utility_agent_log_size_check_op |
| neo_agent_handoff_limit_check | length, limit（int） | utility_agent_handoff_limit_check_op |
| neo_agent_timeout_mode_check | mode（str） | utility_agent_timeout_mode_check_op |
| neo_agent_tool_count_check | tool_count, limit（int） | utility_agent_tool_count_check_op |

## 配線の形

- wire_*.py は run(params) を持ち、params の欠けや型の誤りは ValueError か TypeError にする。
- assist_ops29 の次として、assist_ops30 に 8 件を登録し、serve_main の配信 op に加える。
- 学習の状態と既存の上限は変えない。

## 候補表

| ID | 順番 | 見積もり行 | 内容 | 設計書 |
| --- | --- | --- | --- | --- |
| W129 | 401 | 90 | エージェントの一時停止の理由の検査（reason）の配線 | user-utilities-32.md |
| W130 | 401 | 90 | エージェントの再試行回数の検査（count, limit）の配線 | user-utilities-32.md |
| W131 | 401 | 90 | エージェントの記憶件数の上限の検査（count, limit）の配線 | user-utilities-32.md |
| W132 | 401 | 90 | エージェントの入力の大きさの検査（text）の配線 | user-utilities-32.md |
| W133 | 401 | 90 | エージェントのログ行数の上限の検査（lines, limit）の配線 | user-utilities-32.md |
| W134 | 401 | 90 | エージェントの引き継ぎの長さの上限の検査（length, limit）の配線 | user-utilities-32.md |
| W135 | 401 | 90 | エージェントの時間制限の方式の検査（mode）の配線 | user-utilities-32.md |
| W136 | 401 | 90 | エージェントの道具の数の上限の検査（tool_count, limit）の配線 | user-utilities-32.md |
