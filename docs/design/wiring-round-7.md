# 接続の第七陣（8 件の並列作業）

> 目的: 第六陣の報告に残った欠けを埋める。会話の指示が応答に効くこと、時間帯で止まった学習の後続の扱い、神経モデルの配信の通し確認、画面の操作の実機確認、Python 試験の一括実行。
> 状態: 実施中
> 最終確認日: 2026-12-19

## 1. 作業一覧（並列 8 件）

| No | 作業 | 接続先 | 完了条件 |
| --- | --- | --- | --- |
| X71 | パッケージの応答（package_run）が会話の指示（system_prompt）を読み、応答の要求に入れる | core/cmd/mods/train/package.py、test_package*.py | 指示を入れた要求で、応答の前に指示が入ることを試験で確かめる。指示が空なら従来どおり |
| X72 | train-all で時間帯の外に止まった N-gram の後のパッケージ化を決める（作らず、理由を結果に出す） | core/cmd/mods/train/cli_pipeline.py（train_all_op）、test_train_all*.py | 時間帯で止まったら package を作らず、理由 outside_window を結果に出す。試験あり |
| X73 | --arch gru の学習結果を配信（package_run）まで通す試験を足す（小さな設定で） | core/cmd/mods/train、test_gru_serve_path.py | 学習→パッケージ→応答が通り、応答文字列が空でない。試験あり |
| X74 | 学習画面に、学習の種類（ngram / gru）を選ぶ欄を置く（既定は ngram） | gui/learn（index.html、app.js） | 欄の値が run の要求に入る。試験あり |
| X75 | エージェントの停止ボタンを、煙試験で実機（Playwright）確認する | tools/gui/test_screen_smoke.js または test_agent_stop.js | 停止の要求が中断の op を送り、「中断」の結果が出る。試験あり |
| X76 | チャットの発言コピーを、煙試験で実機確認する（クリップボードの書き込みは権限を与えて確かめる） | tools/gui/test_screen_smoke.js、gui/chat | コピーの後にクリップボードの文字列が本文と一致する。試験あり |
| X77 | run_all.sh に Python 試験（core/cmd/mods/train の test_*.py）を加え、一括で件数を出す | tools/gui/run_all.sh（名前は変えず、Python も回す）、docs/design/testing-and-compatibility.md | 一つのコマンドで Node と Python の件数と失敗数が出る |
| X78 | 第六陣の残りの確認: 学習画面の残り時間（W43）とエージェント停止（W41）の設計書の状態を、実装に合わせて更新する | docs/design/wiring-round-6.md、docs/design/gui-learn.md（あれば） | 設計書の状態が実装と一致し、check_docs が通る |

## 2. 進め方

- 8 件はそれぞれ独立したサブエージェントに渡す。
- 既に動いているものは、試験で到達を確かめるだけにし、重複して作らない。
- 完了後、親が試験を再実行し、通ったものだけを commit する。
