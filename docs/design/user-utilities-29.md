# 利用者の補助機能の配線（第十三陣）

> 目的: 既存の純粋な検査・判定の関数を、学習画面と配信 op から呼べるようにする。利用者が、自分の計算機に合うモデルか、評価が良くなったか、再開点はどこか、画像チャットの入力が正しいか、データの分割比と書き出し名が正しいかを、画面で確かめられるようにする。
> 状態: 実装中（W105〜W112）
> 最終確認日: 2026-12-20

## 対象の関数

| ID | モジュール.関数 | 利用者の目的 |
| --- | --- | --- |
| W105 | neo_model_fit_check.neo_model_fit_check(model_gb, avail_gb) | モデルの大きさが空きメモリに収まるかを確かめる |
| W106 | neo_eval_gate.judge(diff, pooled_stdev) | 評価の差が有意かを判定する |
| W107 | neo_checkpoint_plan.resume_point(checkpoints, wanted_step) | 再開する時に使うチェックポイントを選ぶ |
| W108 | neo_chat_image_prompt_check.neo_chat_image_prompt_check(prompt) | 画像生成の指示文が空でなく長すぎないかを検査する |
| W109 | neo_chat_image_seed_check.neo_chat_image_seed_check(seed) | 画像生成の乱数の種が有効かを検査する |
| W110 | neo_dataset_split_ratio_check.neo_dataset_split_ratio_check(train, valid, test) | 学習・検証・評価の分割比が合計 1 になるかを検査する |
| W111 | neo_model_license_check.neo_model_license_check(license_name) | モデルのライセンス名が既知の物かを検査する |
| W112 | neo_export_name.export_filename(model, version) | 書き出すファイル名をモデル名と版から作る |

各行は wire_*.py と test_wire_*.py、assist_ops27 の登録、serve_main の登録を一組にして配線する。
