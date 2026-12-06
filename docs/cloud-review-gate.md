# クラウドの PR ゲート（開発手順）

> 状態: 実装済み / 最終確認日: 2026-12-06 / 正本: このファイル（日本語）

## 要約

検査（1）と証跡（2）がそろった後に push して PR を作成し、CI（3）と CodeRabbit（4）を確認してから main へマージします。

1. CI と同じ検査（`tools/cloud/ci_steps.sh`）が通る。
2. `/code-review` と code-reviewer のレビュー証跡があり、どちらも結果が「実施」で、今の HEAD を対象にしている。
3. CI の `check` が全て成功する。
4. CodeRabbit の結果を確認して証跡に書く。未着なら「未着」と記録して進める（cloud-review の手順。CodeRabbit は補助のレビューで、必須の CI ではない）。

省略は成功として扱いません。証跡の結果が「省略」の時は、マージしません。

## 目的

- レビューや CI の省略を、人の記憶ではなく手順で防ぐ。
- 検査した HEAD と、マージされる SHA を一致させる（検査後の変更を混ぜない）。
- 証跡（レビューの結果と CodeRabbit の確認）を PR のコメントに残す。

## 構成

| ファイル | 役割 |
| --- | --- |
| `tools/cloud/ci_steps.sh` | `.github/workflows/ci.yml` の check ジョブと同じ手順を、ローカルで順に実行する |
| `tools/cloud/review_prep.sh` | base からの差分（`diff.patch`・`stat.txt`）と、レビュー担当への指示ファイルを書き出す |
| `tools/cloud/pr_gate.sh` | 上の検査と証跡を確かめ、push・PR 作成・CI 待ち・CodeRabbit 確認・証跡コメント・マージを行う |

## 使い方

1. 作業ブランチでコミットする（作業ツリーは clean にする）。
2. `tools/cloud/review_prep.sh <出力ディレクトリ> origin/main` で差分を書き出す。
3. `/code-review` を実行し、結果を `code-review.md` に書く。先頭行は `結果: 実施`（または `結果: 省略`）。
4. code-reviewer に指示ファイルを渡し、結果を `code-reviewer.md` に書く。先頭行は同じ形式。
5. 今の HEAD の SHA を `reviewed_sha.txt` に書く（レビューした HEAD と一致させる）。
6. `tools/cloud/pr_gate.sh "<PRタイトル>" <本文ファイル> <証跡ディレクトリ>` を実行する。CI とCodeRabbit の待ちがあるため、`run_in_background` で実行し、完了の通知を待つ。

## 判定の詳細

- **CI**: `check` の結果を1件ずつ見て、全て `success` の時だけ進む。待ちは最大20分。
- **CodeRabbit**: 今の SHA に対するレビュー（`commit_id` が一致するもの）だけを数える。最大10分待つ。来なければ「未着」と記録して進める。
- **マージ**: CI が全て成功し、証跡の結果が「実施」の時にマージする。検査した SHA を指定し（`sha` の固定）、直前に HEAD が一致するかを確かめる。

## 既知の限界

- 証跡の「実施」は自己申告で、レビューの実行ログは検証しない。
- CodeRabbit は、今の SHA へのレビューが1件以上あるかだけを見る。指摘の内容は読まない。
- `ci_steps.sh` は `ci.yml` を手で写している。`ci.yml` を変えたら、両方を同じに直す。
- リポジトリ名は `pr_gate.sh` に固定している。移管時は直す。
- CodeRabbit が PR のレビュー（reviews）ではなく issue コメントで応答した場合は、「未着」と記録される。
- 未着でもマージする方針のため、マージには人の確認が入らない。CI と証跡の自己申告だけで進む。

## 関連

- [設計書ルール](../.claude/cloud-rules/DESIGN_DOCS_RULES.md)
- [ベンチマーク（v1 ドラフト）](benchmark-v1-draft.md)（`oll bench-table` の仕様）
