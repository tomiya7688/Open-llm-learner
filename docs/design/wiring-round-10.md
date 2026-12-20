# 利用者の機能の配線（第十陣）

> 目的: 第九陣で残った未実装と未確認の項目を、画面と試験で閉じる。
> 状態: 設計中

## 1. 対象

- Z101 チャット画面の段階表示（stream の断片を逐次描画する）。gui/chat/app.js。
- Z102 チャット画面の中断ボタンと段階表示の連携。gui/chat/app.js。
- Z103 会話の指示の保存: パッケージのフォルダに system_prompt.txt を置き、package_describe が読む。core/cmd/mods/train/package.py。
- Z104 一括実行の gru を画面から通す煙試験。tools/gui。
- Z105 チェックポイントの件数と容量の上限。保存の処理に上限を入れ、超えたら古い順に消す。core/cmd/mods/train。
- Z106 学習画面の時間帯入力の画面試験。tools/gui。
- Z107 エージェント画面の中断文言の反例試験（文言が違えば失敗する）。tools/gui。
- Z108 gru の評価値を既存の ngram の評価値と並べて表示する試験。core/cmd/mods/train。
- Z109 第十陣の設計書の状態更新。docs/design。

## 2. 受け入れ条件

- 各項目に、画面または CLI で使える形の試験が一つ以上あること。
- 既存の試験が通ること。

## 3. 実装の結果

実装の有無は、対応するファイルと関数を読んで確かめた。試験は名前と件数を数えただけで、実行していない（実行の結果は含まない）。

| 項目 | 結果 | 実装（ファイルと関数） | 試験（ファイルと件数） |
| --- | --- | --- | --- |
| Z101 | 実装済み | gui/chat/app.js の段階応答の読み取りと逐次描画（readPieces・onPiece） | tools/gui/test_chat_stream_render.js（10 件） |
| Z102 | 実装済み | gui/chat/app.js の中断時に届いた本文を残す処理（onPiece・中止の分岐） | tools/gui/test_chat_stop_partial.js（2 件） |
| Z103 | 一部（関数・読込は実装済み。HTTP 口は未実装） | core/cmd/mods/train/package.py の package_system_prompt_save・_read_system_prompt・package_describe・package_stream。HTTP の口からは呼ばれていない（呼び出しはテストのみ） | core/cmd/mods/train/test_package_prompt_file.py（6 件）、test_package_run_prompt_file.py（6 件）、test_package_stream_prompt_file.py（7 件）、test_package_prompt_roundtrip.py（1 件）。計 20 件を数えた（旧記載は 17 件） |
| Z104 | 実装済み | gui/learn/app.js の学習の種類と arch の選択肢（gru を含む） | tools/gui/test_train_all_gru_smoke.js（4 件） |
| Z105 | 実装済み | core/cmd/mods/train/checkpoint_cap.py。trainer.py の apply_checkpoint_cap が保存のたびに呼ぶ（1512 行付近）。checkpoint_limits.py は変更していない | core/cmd/mods/train/test_checkpoint_cap.py（6 件）、test_train_all_checkpoint_cap.py（2 件） |
| Z106 | 実装済み | gui/learn/app.js の時間帯の検査（run_window_start・run_window_end） | tools/gui/test_learn_window_input.js（6 件） |
| Z107 | 実装済み | gui/agent/ の中断の文言（「中断（N ステップ）」） | tools/gui/test_agent_interrupt_negative.js（3 件） |
| Z108 | 実装済み | core/cmd/mods/train/cli_pipeline.py の eval_summary（gru と ngram で同じキー） | core/cmd/mods/train/test_eval_summary_compare.py（3 件） |
| Z109 | 実装済み（本表で更新） | docs/design/wiring-round-10.md の本節 | 文書検査 `python3 tools/check_docs.py`（未実行） |

- 実装済み 8 件、一部 1 件（Z103）、未確認 0 件。
- 旧記載の訂正: Z103 の「読み込みと保存は未実装」は、保存・読込の関数が存在するため「HTTP 口が未実装」に改めた。Z105 の「保存処理への組み込みは未実施」は、trainer.py で組み込み済みを確認したため改めた。
- 実ブラウザとサーバーの結合（Z101・Z102）、サーバー側の生成停止（Z102）、実際の学習・評価（Z104・Z108）は、これまでどおり未確認。
