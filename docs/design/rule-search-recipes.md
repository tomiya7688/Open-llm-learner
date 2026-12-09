# 学習しない Recipe（キーワード・正規表現・テンプレート・BM25）

> 状態: 実装済み
> 最終確認日: 2026-12-09

Status: **implemented**

## 要約

Taskによっては学習モデルが要りません。この文書は、学習を行わない検索・照合・整形の Recipe を正式な候補として定めます。対象は、キーワード照合・正規表現照合・テンプレート整形（学習しない）と、BM25 の検索（文書頻度だけを数える）です。いずれも神経の重みを使わず、成果物は小さな JSON です。

## 1. 目的

[手法選択マトリクス](method-selection-matrix.md) §5 は、Keyword Search・Regex・Template・BM25 を「Fallback ではなく正式な Recipe 候補」と定めています。この文書はその実装の仕様です。

## 2. Recipe の種類

| 種類 | 学習 | 入力 | 出力 |
| --- | --- | --- | --- |
| keyword | しない（語の一覧を保存） | 文字列 | 全ての語が含まれるか（`matched`）と、見つかった語 |
| regex | しない（パターンを保存） | 文字列 | 一致するか（`matched`）と、一致した文字列（最大 50 件） |
| template | しない（テンプレートを保存） | 値の辞書（`values`） | 埋め込んだ文字列（`text`） |
| bm25 | 文書頻度を数える | 検索語と上位件数 | 文書の番号と得点の順位 |
| ranker（線形の順位付け） | 組の正解・不正解からロジスティック回帰を学習する | 問いと候補の一覧 | 候補を得点の高い順に並べたもの |

## 3. 成果物

- 形式は `open-llm-learner.rule` の版 1。ファイルは `rule.json` の一つだけです。
- 中身は `kind` と `params`（keyword は `terms`、regex は `pattern`、template は `template`）です。
- bm25 は `open-llm-learner.bm25` の版 1 で `bm25.json` に保存します。文書数・平均の長さ・文書頻度の表・文書ごとの長さを持ちます。

## 4. 入口（op）

- `rule_build`: 種類と `params` を検査し、`rule.json` を書きます。学習の手順はありません。
- `rule_run`: `rule.json` を読み、種類に応じた照合・整形を行います。
- `bm25_build`: 文書（1 行 1 文書）から `bm25.json` を作ります。
- `bm25_search`: 検索語で上位の文書を返します。

## 5. 入力の制限

- keyword の語は 1 件から 50 件、各語は空でなく 100 文字以内です。
- regex のパターンは 200 文字以内で、コンパイルできる必要があります。
- template は 2000 文字以内です。`{name}` の形の欄を使い、値が無い欄は入力の誤りにします。
- 照合する文字列は 4096 バイト以内です。
- 成果物（`rule.json`・`bm25.json`・`ranker.json`）は 64 MiB 以内です。読む前に大きさを確かめ、超えたら拒否します（`artifact_size.py`、試験 `test_artifact_size.py`）。
- BM25 の文書は 10,000 件以内、検索語は 50 語以内です。

## 6. 限界

- regex は Python の `re` を使うため、時間の上限をかけられません。パターンの長さと入力の大きさで抑えます。壊滅的な後戻りを完全には防げないことを残件とします。
- BM25 は語の区切りを単語文字の連なりで行い、空白の無い日本語（かな・漢字）は文字ごとの語にします。単語の区切りや同義語を見る形態素解析は扱いません。
- Linear Ranker は語の一致だけを特徴にするため、言い換えや意味の近さは捉えられません。
- 実装状況: keyword・regex・template（`rule_build`・`rule_run`）、bm25（`bm25_build`・`bm25_search`）、線形の順位付け（`ranker_train`・`ranker_rank`・`ranker_evaluate`）を実装済みです。Go の入口にも配線済みです。

## 7. 試験

- `test_rule_recipe.py`: 種類ごとの作成・照合・整形、入力の誤りの拒否、成果物の読み直し。
- `test_bm25.py`: 文書頻度と得点の順位、同点の順、空の検索語の扱い、成果物の読み直し。
- Go: `TestRuleRecipeOverGo`（rule_build から rule_run まで）。

## 8. 線形の順位付け（ranker）

- 実装済み: `ranker_train` は「問い TAB 候補 TAB 正解（0 か 1）」の組から、語の一致を特徴にした線形モデルを SGD で学習し、`ranker.json`（形式 `open-llm-learner.ranker` 版 1、重みは 4096 の表）に保存します。`ranker_rank` は候補を得点の高い順に並べ、`ranker_evaluate` は問いごとに得点の一番の候補が正解かを数えます（上位 1 件の正解率）。
- 語の区切りは BM25 と同じです。学習は seed を固定すると同じ重みになります。
- 限界: 特徴は共通の語だけです。言い換えや意味の近さは見ません。学習データが少ないと、一致の無い候補の順位は偶然に左右されます。
- 試験: `test_ranker.py`（順位・評価・再現・データと要求の誤りの拒否）。Go は `TestRankerOverGo`。

## 9. 不正入力の拒否の試験（U183）

`test_recipe_refusals.py` は、n-gram・BM25・ranker・ルール・エージェントの入力検査の拒否を、文言で確かめます。成果物の形式や版の誤り、欠けた成果物、範囲外の引数を含みます。
