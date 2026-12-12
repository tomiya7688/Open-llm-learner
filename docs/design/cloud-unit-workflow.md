# クラウドの作業単位（「次」1回の流れ）

> 目的: 「次」1回で、設計・実装・評価を一つの作業単位として閉じ、量のゲートが通るまで同じターンで続ける仕組みを定める。
> 状態: 実装済み（開発の運用。アプリの機能ではない）
> 最終確認日: 2026-12-11

## 要約

作業単位は、約 5000 行（追加＋削除）を目安にした変更のまとまりである。「次」を受けたら、候補表（`UNIT_BACKLOG.tsv`）から順番に候補を選び、設計書・実装・試験・評価を行う。量のゲート（`unit_gate.sh`）が通るまで、途中で報告せずに同じターンで続ける。ゲートの判定・評価の結果・停止フックの状態は、この文書のとおりに `.git` の中に残す。

## 範囲

- 含む: 候補表、単位の開始と停止（停止フック）、量の測定、量のゲートの判定と証跡、評価の一括実行、候補表の検査。
- 含まない: 学習や推論などのアプリの機能（各機能の設計書に書く）、PR の作成と統合（依頼があった時だけ行い、`cloud-review` と `pr_gate.sh` に従う）。

## 決めたこと

- 1 ターン＝1 単位。「次」の一回で、ゲートが exit 0 になるまで同じターンで続ける。途中の経過は報告しない。
- 量は `origin/main` からの差分ではなく、単位の基点（`unit_start.sh` が記録した HEAD）からの差分で測る。複数の単位が一つの基点に積み上がらないようにするため。
- 報告してよい下限は目安の 80%（4000 行）。目安は 5000 行。
- 候補が足りない時（残りの必要量に対して候補の合計が少ない）は、既存部分の改良を候補表に足してから続ける。同じ内容の言い換えや空の追記で量を稼がない。
- 評価は `unit_eval.sh` で一度に行う。失敗は表の先頭に並べ、各項目の時間を秒で書く。成功扱いにしない。表は `render_eval_table.sh` が作り、並べ方と書式は `test_render_eval_table.py`（失敗の先頭・通過の順・参考の「-」・失敗の秒）で確かめる。
- 量のゲートの判定は、基点ごとに `.git/unit/evidence/gate-<基点>.tsv` へ一行ずつ残す（時刻・HEAD・基点・実測・判定）。

## 仕組み

| 部品 | 役割 | 入出力 |
| --- | --- | --- |
| `.claude/cloud-rules/UNIT_BACKLOG.tsv` | 候補（id・順番・見積もり・作業・設計書） | 候補表 |
| `tools/cloud/check_backlog.py` | 候補表の形（列・id の重複・見積もり・設計書の実在）と、完了表（`UNIT_BACKLOG_DONE.tsv`）と同じ id が候補表に残っていないかを検査する | 問題の一覧・終了コード |
| `tools/cloud/check_ops.py` | trainer.OPS の各 op が Go の入口（handler）と試験に載っているかを確かめる | 問題の一覧・終了コード |
| `tools/cloud/check_op_tests.py` | trainer.OPS の登録（`"名前": 関数` の行）が、学習MODの試験（`test_*.py`・`*_test.go`）のどこかに名前として現れるかを確かめる。試験の無い op の名前を表示する | 問題の一覧・終了コード |
| `tools/cloud/check_subagent.py` | 実装コミットに Implemented-By の記録があり、model が許可内かを確かめる | OK・NG の一覧・終了コード |
| `tools/cloud/pick_units.py` | 候補を順番に選び、目安に近い合計を出す | 選んだ候補と合計 |
| `tools/cloud/unit_start.sh` | 「次」の開始時に、基点（HEAD）・ループ数・有効の印を `.git/unit` に記録する | 状態ファイル |
| `tools/cloud/unit_size.sh` | 基点からの追加・削除の合計を測る | 合計と目安の割合 |
| `tools/cloud/unit_gate.sh` | 量を判定し、exit 0（報告してよい）・2（まだ足りない）・3（候補が足りない）を返す。判定を証跡に残す | 終了コード・証跡 |
| `tools/cloud/unit_status.sh` | 今の状態（有効・基点・ループ数）と、判定の直近の履歴を表示する（読むだけ） | 表示 |
| `tools/cloud/unit_stop.py` | 停止フック。有効な単位でゲートが通らなければ、止めずに続けさせる（上限 60 回） | 停止の判断（JSON） |
| `tools/cloud/unit_eval.sh` | 文書の検査・リンク・CI と同じ検査・学習MODの試験・停止フックの試験・候補表の試験・変更量を一度に行い、表にまとめる | 証跡（表と TSV） |

判定の流れ: 「次」→ `unit_start.sh`（基点を記録）→ 候補を実装 → `unit_gate.sh` → exit 2・3 なら続ける、exit 0 なら `unit_eval.sh` で評価して報告する。停止フックは、ゲートが通るまで止めさせない。

## 試験

- 停止フック: `tools/cloud/test_unit_stop.py` が、未開始・ゲート通過・ゲート未通過（ループ数を増やす）・ループ上限の四つの判定を一時リポジトリで確かめる。
- 開始と合図: `tools/cloud/test_unit_start.py` が、開始時の基点・ループ数・有効の印を確かめる。`tools/cloud/test_prompt_hook.py` が、「次」の時だけ単位を始めることを確かめる。
- 変更量: `tools/cloud/test_unit_size.py` が、追加と削除の合計・生成物の除外・バイナリの扱いを確かめる。
- 候補表: `tools/cloud/test_pick_units.py` が候補の選び方を確かめる。`tools/cloud/test_check_backlog.py` が候補表の検査（列の数・id の重複・見積もり・設計書の実在・完了表との id の重複）の誤りを見つけることを確かめる。`check_backlog.py` は CI でも候補表の形を確かめる。
- 量のゲート: `tools/cloud/test_unit_gate.py` が、測定だけを偽物にして `unit_gate.sh` の exit 0・2・3 と証跡の追記を確かめる。
- 候補の合計の一致: `tools/cloud/test_unit_gate_sum.py` が、`unit_gate.sh` の表示する「候補の見積もり合計」と、作業表の 3 列目（見積もり行数）の合計が一致することを一時リポジトリで確かめる（小さな表と実際の表の二件）。
- 学習MODの op: `tools/cloud/test_check_ops.py` が、`check_ops.py` の読み取り・検出・終了コードを一時フォルダの偽の入力で確かめる（`CheckOpsTest`）。
- 実装の委任: `tools/cloud/test_check_subagent.py` が、`check_subagent.py` の記録の有無と model の許可を一時 git リポジトリで確かめる（`CheckSubagentTest`）。

## check_ops.py

- 目的: 学習MODの trainer.OPS にある各 op が、Go の入口（main.go の `handler("op")`）と試験に載っていることを確かめる。載っていない op を、追加の作業の前に見つける。
- 失敗の条件（いずれも exit 1）:
  - Go の入口が無い: trainer.OPS にあり、main.go の `handler` に無い op。
  - 試験に現れない: trainer.OPS にあり、試験のファイル（`test_*.py`・`*_test.go`）に名前が現れない op。
  - trainer.OPS に無い: main.go にだけある op。
- 成功の条件: 三つの対応が揃うと exit 0 を返し、「問題なし（件数）」を表示する。
- 試験（`tools/cloud/test_check_ops.py`）:
  - `CheckOpsTest.test_ops_in_trainer_reads_op_names`: OPS の辞書から op の名前だけを読む。
  - `CheckOpsTest.test_ops_in_go_reads_handler_names`: `handler("op")` の名前だけを読む。
  - `CheckOpsTest.test_op_missing_in_go_is_found`: Go の入口が無い op を見つける。
  - `CheckOpsTest.test_op_without_test_is_found`: 試験に現れない op を見つける。
  - `CheckOpsTest.test_go_only_op_is_found`: trainer.OPS に無い op を見つける。
  - `CheckOpsTest.test_main_returns_zero_when_no_problem`: 問題が無いとき 0 を返す。

## check_subagent.py

- 目的: 「次」で作った実装コミットに、実装したサブエージェントの種類と model の記録（`Implemented-By: subagent model=...`）があることを確かめる。`origin/main` より後のコミットのうち、`core/`・`tools/`・`docs/`・`.claude/cloud-rules/` を変えたものだけを対象にする。
- 失敗の条件（いずれも exit 1）:
  - 記録が無い: 対象のコミット本文に `Implemented-By` の行が無い。
  - model が許可外: model が haiku・sonnet・opus のどれでもない（例: `model=gpt`）。
- 成功の条件: 対象のコミットがすべて記録済みで許可内なら exit 0 を返す。対象外のコミット（上の範囲に無いファイルだけのコミット）は検査せず、表示もしない。
- 試験（`tools/cloud/test_check_subagent.py`）:
  - `CheckSubagentTest.test_allowed_model_passes`: 許可内の `model=haiku` の記録がある実装コミットを OK にする。
  - `CheckSubagentTest.test_missing_record_fails`: 記録の無い実装コミットを失敗にする。
  - `CheckSubagentTest.test_disallowed_model_fails`: 許可外の `model=gpt` を失敗にする。
  - `CheckSubagentTest.test_non_code_commit_is_skipped`: 対象の外のコミットを検査しない。
  - `CheckSubagentTest.test_rules_only_commit_is_not_checked`: ルール文書だけのコミットを対象外にする。
  - `CheckSubagentTest.test_backlog_only_with_record_passes`: 作業表だけで Backlog-Update に作業IDがあれば OK にする。
  - `CheckSubagentTest.test_backlog_only_without_record_fails`: 作業表だけで Backlog-Update が無ければ NG にする。
  - `CheckSubagentTest.test_backlog_comma_separated_ids_fail`: Backlog-Update のカンマ区切りの作業IDを NG にする。
  - `CheckSubagentTest.test_code_without_implemented_by_fails`: コードの変更で Implemented-By が無ければ NG にする。
  - `CheckSubagentTest.test_mixed_code_and_backlog_needs_both`: コードと作業表を同時に変えたコミットは両方の記録が必要とする。

## 制限と残件

- 判定の証跡は、初期の行が列の少ない形式（時刻・HEAD・基点・実測・判定）のまま残っている。新しい行は、候補の合計と残りの必要量を含む。
- 量の測定は、コミットされていない変更を含まない。ゲートの前に変更をコミットすること。
- 目安の 5000 行は、生成物やロックファイルの変更を含めると大きくなる。`unit_size.sh` の数え方は U29 で試験を足す。
- PR の作成と統合は、この文書の範囲外（`cloud-review` と `pr_gate.sh` に従う）。
