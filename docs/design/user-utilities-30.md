# 利用者の補助機能の配線（第十四陣）

> 目的: 学習と画像チャットと評価で、利用者が入力を誤った時に分かりやすく止めるための検査の関数を、配信 op から呼べるようにする。例えば、文脈の長さが上限に収まるか、評価が前回より悪化したか、画像の手数や大きさが正しいか、データの形式や語彙の大きさが妥当か、を確かめる。
> 状態: 実装中（W113〜W120）
> 最終確認日: 2026-12-20

## 対象の関数

| ID | モジュール.関数 | 利用者の目的 |
| --- | --- | --- |
| W113 | neo_context_fit_check.context_fit_check(context_len, max_len) | 文脈の長さが上限に収まるかを確かめる |
| W114 | neo_eval_regress_check.neo_eval_regress_check(now, prev) | 評価が前回より悪化していないかを確かめる |
| W115 | neo_chat_image_steps_check.neo_chat_image_steps_check(steps) | 画像生成の手数が範囲内かを検査する |
| W116 | neo_chat_image_resolution_check.neo_chat_image_resolution_check(width, height) | 画像生成の大きさが範囲内かを検査する |
| W117 | neo_dataset_format_check.neo_dataset_format_check(fmt) | データの形式名が既知かを検査する |
| W118 | neo_vocab_size_check.neo_vocab_size_check(size) | 語彙の大きさが妥当かを検査する |
| W119 | neo_train_eval_every_check.neo_train_eval_every_check(every) | 評価を行う間隔の値が妥当かを検査する |
| W120 | neo_agent_step_limit_check.neo_agent_step_limit_check(steps, limit) | エージェントの手順数が上限内かを検査する |

各行は wire_*.py と test_wire_*.py、assist_ops28 の登録、serve_main の登録を一組にして配線する。
