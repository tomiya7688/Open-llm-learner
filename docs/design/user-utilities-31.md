# 利用者の補助機能の配線（第十五陣）

> 目的: 画像チャットの指示・画質、チェックポイントの保存数と間隔、モデルの大きさ、データの分割比、評価の合格、エージェントの待ち時間を、配信 op から検査できるようにする。入力が誤っている時は、利用者に分かる理由で止める。
> 状態: 実装済み（配線・登録・試験まで）
> 最終確認日: 2026-12-20

## 対象の関数

| ID | モジュール.関数 | 利用者の目的 |
| --- | --- | --- |
| W121 | neo_chat_image_negative_check.neo_chat_image_negative_check(negative) | 画像生成の除外指示が正しいかを検査する |
| W122 | neo_chat_image_quality_check.neo_chat_image_quality_check(quality) | 画像生成の画質の指定が既知の物かを検査する |
| W123 | neo_checkpoint_keep_check.neo_checkpoint_keep_check(keep, saved) | 残すチェックポイントの数が妥当かを検査する |
| W124 | neo_checkpoint_interval_check.neo_checkpoint_interval_check(interval, total_steps) | チェックポイントの保存間隔が総ステップに対して妥当かを検査する |
| W125 | neo_model_param_check.neo_model_param_check(params, limit) | モデルのパラメーター数が上限内かを検査する |
| W126 | neo_dataset_split_sum_check.neo_dataset_split_sum_check(ratios) | データの分割比の合計が 1 になるかを検査する |
| W127 | neo_eval_pass_check.eval_pass_check(score, threshold) | 評価の点数が合格の基準を満たすかを判定する |
| W128 | neo_agent_timeout_check.neo_agent_timeout_check(seconds, limit) | エージェントの待ち時間が上限内かを検査する |

各行は wire_*.py と test_wire_*.py、assist_ops29 の登録、serve_main の登録を一組にして配線する。
