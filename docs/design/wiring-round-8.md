# 接続の第八陣（8 件の並列作業）

> 目的: 第七陣で残った欠けを埋める。学習画面の主フォームと一括実行の画面に、学習の種類と時間帯の欄を置く。段階応答と CLI の後続にも、会話の指示と時間帯の扱いを揃える。
> 状態: 一部完了（Y81〜Y87 は実装と試験が済み、Y88 は未実施）
> 最終確認日: 2026-12-19

## 1. 作業一覧（並列 8 件）

| No | 作業 | 接続先 | 完了条件 |
| --- | --- | --- | --- |
| Y81 | 学習画面の主フォームに学習の種類（ngram / gru）の欄を足す（既定は ngram）。検査 validateTrain は両方を受ける | gui/learn（index.html、app.js、検査の純粋関数）、tools/gui | 欄の値が学習の要求の arch に入り、既存の transformer・lstm は変わらない。試験あり |
| Y82 | 一括実行の画面（train-all）に時間帯（window）の欄を足し、train_all_request.js が要求に入れる | gui/learn（train_all_request.js、index.html）、tools/gui | 時間帯の値が要求の window に入る。空なら従来どおり。試験あり |
| Y83 | 段階応答（package_stream）にも会話の指示（system_prompt）を入れる | core/cmd/mods/train/package.py、test_package_system.py | 段階応答の生成に指示が前置される。空なら従来どおり。試験あり |
| Y84 | 神経モデル（trainer.generate）経路で、会話の指示が応答に入ることを試験で確かめる | core/cmd/mods/train（trainer.py の generate 経路の試験） | 指示を入れた要求で、神経モデルの応答の前に指示が入る。試験あり |
| Y85 | CLI の run_with_window・run_with_eval も、止まった後にパッケージを作らず、止まりの理由を結果に出す | core/cmd/mods/train/cli_pipeline.py、test_cli_pipeline*.py | 時間帯の外で止まると package_build と runtime_export を作らない。試験あり |
| Y86 | train-all の時間帯停止を、小さな N-gram の実学習で通す試験を足す（時間帯を過去に設定） | core/cmd/mods/train/test_train_all_real_window.py | 実学習が時間帯の外で止まり、パッケージを作らず、理由 outside_window が出る。試験あり |
| Y87 | チャットから会話の指示と生成設定が段階応答まで届く煙試験を足す | tools/gui（煙試験）、gui/chat | 指示の値が package_stream の要求に入る。試験あり |
| Y88 | 第七陣の設計書（wiring-round-7.md）の X72・X74 の状態を、第八陣の結果に合わせて更新する | docs/design/wiring-round-7.md | 状態が実装と一致し、check_docs が通る |

## 2. 進め方

- 8 件はそれぞれ独立したサブエージェントに渡す。
- 既に動いているものは、試験で到達を確かめるだけにし、重複して作らない。
- 完了後、親が試験を再実行し、通ったものだけを commit する。

## 3. 実装の結果

確認日は 2026-12-19 です。Python の試験は `core/cmd/mods/train` で `python3 -m unittest` を、Node の試験は `tools/gui` で `node --test` を実行しました。

- Y81（学習の種類の欄）: 実装済みです。主フォームの `t-kind` は既定が「構造の欄に従う」（空）で、ngram と gru を選べます。空の時は従来どおり arch の欄（transformer・lstm）を使います。表の完了条件にある「既定は ngram」とは異なるため、この結果を正とします。試験は `tools/gui/test_learn_kind_field.js` ほか関連の試験（5 ファイル・18 件）が通りました。
- Y82（train-all の時間帯の欄）: 実装済みです。`trainall-window` の値は `train_all_request.js` で形を確かめ、正しい時だけ要求の window に入ります。空の時は入れません。関連する Node の試験（`tools/gui/test_learn_run_window.js` を含む）が通りました。
- Y83（段階応答の会話の指示）: 実装済みです。`package.py` の `_with_system` が、指示を利用者の文の前に置きます。空の時は従来どおりです。試験 `core/cmd/mods/train/test_package_system.py` が通りました。
- Y84（神経モデル経路の会話の指示）: 試験 `core/cmd/mods/train/test_neural_system_prompt.py` が通りました。指示が応答の前に入ることを確かめています。
- Y85（CLI の時間帯と評価の停止）: 実装済みです。`run_with_window` と `run_with_eval` は、時間帯の外で止まると `package_build` と `runtime_export` を作らず、`paused`・`reason`・`skipped` を結果に出します。`serve_main.main` は `run_with_eval` を呼び、`--eval` が無い時は `run_with_window` と同じ動きになります。試験 `test_cli_pipeline_pause.py` と `test_cli_pipeline_window.py` が通りました。`cli_pipeline.py` の `run_with_window` の補足にある「serve_main は run を呼ぶ」は古い記述です。
- Y86（train-all の実学習の時間帯停止）: 実装済みです。`test_train_all_real_window.py` は、過去の時間帯では N-gram の実学習が `outside_window` で止まり、パッケージと配信を作らないことを確かめます。時間帯の内では完了することも確かめます。試験が通りました。
- Y87（チャットの指示から段階応答まで）: 煙試験 `tools/gui/test_chat_stream_settings.js`（4 件）が通りました。指示・温度・最大トークンが `package_stream` の要求まで届きます。
- Y88（第七陣の設計書の更新）: 未実施です。`wiring-round-7.md` の X72・X74 の記述は、主フォームの GRU の選択肢と CLI の時間帯が実装された後も「未実装」のままです。次の作業で更新します。

未確認の点: Y81 の既定の扱いは表の記述と異なります。Y88 は未実施です。上記の試験はこの確認の中で実行したものだけで、全体の試験は実行していません。
