# 作業の進め方（「次」1回＝作業単位1つ）

単独の「次」は、現在の目標に沿う作業単位を1つ、確認なしで最後まで進める指示です。この文書は、その1回の流れと完了条件を定めます。
1ターン＝1単位。量の判定は `tools/cloud/unit_gate.sh`（exit 0 になるまで、同じターンの中で候補を続ける。途中で報告して止まらない）。実行の手順は skill `unit-delivery`（`.claude/skills/unit-delivery/SKILL.md`）にあり、評価は `tools/cloud/unit_eval.sh` で一度に行います。

## 1. 単位を決める（作者＝Claude が決め、確認で止まらない）

- 単位は、現在の目標（`docs/README.md` の機能と未完了項目）の中から、**一つの設計として閉じるもの**を選ぶ。
- 変更量の目安は **約5000行（追加＋削除）**。`tools/cloud/unit_size.sh` で測る。
- 単位の大きさは、試験・設計書・検査を含めて数える。目安に届かない時は、次のどちらかで足してから完了を報告する。
  - **次の作業をそのまま同じ単位に進める**（目標の中で次に予定している設計・実装を続けて行う）。これを優先する。
  - 既存の設計の範囲での補完（未実装の仕様の補完、試験の拡充、検査の自動化、既存部分の堅牢化）。
  - 同じ内容の言い換えや、空の追記で水増ししない。

- **候補が足りない時（作者が決める）**: `unit_gate.sh` が候補不足（exit 3）を返したら、利用者に指示を求めず、目標の設計書の残件（「制限と残件」「含まない」「仕様と試験の対応」の未実装項目）から正式な候補を `UNIT_BACKLOG.tsv` に追加し、その候補を自分で選んで実装する。候補は `tools/cloud/check_backlog.py` で形を確かめる。水増しはしない（既存の仕様の範囲の実質的な変更だけ）。

## 2. 設計と実装

1. 設計書を更新する（`docs/README.md` の目次から辿れる親ページ。`design-doc` と `.claude/cloud-rules/DESIGN_DOCS_RULES.md`）。
2. 新規・変更したクラス・関数・メソッドには、宣言直前に日本語の JSON 風コメントを書く（`.claude/cloud-rules/COMMENT_RULES.md`）。新しい試験関数も対象。
3. 変更したファイルだけを整形する（`.claude/cloud-rules/FORMAT_RULES.md`）。
4. 関連する試験を、`-race` などを付けて通す。学習の試験など重いものは、背景実行して終了を待つ。

## 3. 検査（完了条件）

```
python3 tools/check_docs.py docs
python3 tools/check_links.py AGENTS.md docs/README.md
tools/cloud/ci_steps.sh          # 全検査が通ること（「全ての検査が通りました」）
tools/cloud/unit_size.sh origin/main
```

- `check_docs.py` の既存文書の警告は、今回の単位が増やしたものでなければ、残件として報告する。
- `unit_size.sh` が exit 2 の時は、第1節の方法で足してから完了を報告する。
- 変更量の数え方（追加と削除の合計・生成物の除外・バイナリの扱い）は `tools/cloud/test_unit_size.py` で確かめる。

## 4. コミットと push

- 単位ごとに1コミット（または論理的に分けた数コミット）。メッセージは日本語で、何をなぜ変えたかを書く。
- 作業ブランチ（`ccr-52bc5c3a-e8haih`）へ `git push -u origin <branch>`。main へは直接 push しない。
- 署名（Co-Authored-By・Claude-Session の行）は、セッションの指示どおりに付ける。

## 5. レビューと PR（PR を作る指示がある時だけ）

PR を作るのは利用者が求めた時だけ。求められたら `skill cloud-review` に従う。

1. `tools/cloud/review_prep.sh <証跡ディレクトリ> origin/main` で差分を書き出す。
2. `/code-review`（低）と code-reviewer（差分のパスだけを渡す）を実行し、結果を証跡ディレクトリに保存する。
   - 先頭行は「結果: 実施」か「結果: 省略」（省略は理由を1行）。
   - `reviewed_sha.txt` にレビューした HEAD の SHA を書く。
3. 証跡表（`cloud-review` の形式）を PR 本文に書く。
4. `tools/cloud/pr_gate.sh <タイトル> <本文> <証跡>` を `run_in_background` で実行し、終了通知を待つ（CI と CodeRabbit の待ちがあるため長い）。

## 6. 完了報告（一回だけ、簡潔に）

次の5点を日本語で書く。

- **作った単位**: 何を、どの設計に沿って変えたか（1〜2文）。
- **変更量**: `unit_size.sh` の結果（追加・削除・合計、目安に対する割合）。
- **検査**: 実行したコマンドと結果（`ci_steps.sh` などは通過の有無）。
- **未完了・残件**: 既存の警告、GPU 未検証などの検証境界。
- **次の単位の候補**: 目標の中で次に扱うもの。

## 7. 止まる条件（これ以外は確認せず進める）

- 破壊的操作（強制 push・ブランチ削除・他者の未コミット変更を捨てる）。
- 課金・秘密や権限の変更。
- 必須 CI やレビューの迂回。

文脈が約150kトークンを超えそうなら `.claude/cloud-rules/HANDOFF.md` で引き継ぐ。
