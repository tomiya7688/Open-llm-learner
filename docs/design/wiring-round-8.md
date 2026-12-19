# 接続の第八陣（8 件の並列作業）

> 目的: 第七陣で残った欠けを埋める。学習画面の主フォームと一括実行の画面に、学習の種類と時間帯の欄を置く。段階応答と CLI の後続にも、会話の指示と時間帯の扱いを揃える。
> 状態: 実施中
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
