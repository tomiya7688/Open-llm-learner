# ノードの組み合わせ（構造を図で組む）

> 目的: 利用者が、言語処理の構造（Transformer・GRU・N-gram・S4 など）を、ノードをつないで組み立てられるようにする。ComfyUI のように、部品を線でつなぐ形を基本とする。
> 状態: 設計（検査の仕組みは未実装）
> 最終確認日: 2026-12-20

## 1. 考え方

- 部品（ノード）は、学習の構造の一覧（architecture-catalog.md）と、埋め込み・混ぜ合わせ・出力の部品にする。
- 組み立ての結果は、保存できる DSL（JSON）とし、学習と生成は同じ DSL を読む。画面は DSL を編集する見た目だけを担う。
- 最初は一本の鎖（直列）だけを扱い、分岐と合流は後の段階にする。

## 2. DSL の形

```json
{
  "format": "text-eater.graph",
  "version": 1,
  "nodes": [
    {"id": "in", "type": "embed", "params": {"dim": 128}},
    {"id": "b1", "type": "block", "params": {"arch": "gru", "dim": 128}},
    {"id": "out", "type": "head", "params": {"vocab": 4096}}
  ],
  "edges": [["in", "b1"], ["b1", "out"]]
}
```

## 3. 検査（学習の前に必ず通す）

1. 各ノードの id は一意。
2. type は部品の一覧にある名前だけ（未実装の構造は「未実装」として拒否）。
3. edges の端点は存在するノード。
4. 直列の鎖になり、入口は 1 つ、出口は 1 つ。循環は拒否。
5. 隣り合うノードの次元が合う（dim が一致）。
6. 出口は head（語彙の数）で終わる。

## 4. 段階

| 段階 | 内容 |
| --- | --- |
| G1 | 検査の純粋な関数（上の 1〜6）と試験 |
| G2 | 直列の DSL を、既存の学習の構造の設定に変換する |
| G3 | 画面でノードをつないで DSL を編集する（ComfyUI 型の見た目） |
| G4 | 分岐と合流（残差や並列の枝）を扱う |

## 5. 配線先

学習の入口（train）は、構造の名前の代わりに DSL を受け取れるようにする（G2）。DSL を使わない時の既存の挙動は変えない。


## 6. G1 の実装結果

検査は `core/cmd/mods/train/node_graph_check.py` の `check_graph` として実装した（純粋な関数で、問題の文字列の列を返し、問題が無ければ空の列）。試験は `core/cmd/mods/train/test_node_graph_check.py` の 13 件で、正しい例・id の重複・未知の種類・端点の欠落・次元の不一致・出口が無い場合・出口や入口が複数の場合・循環・形の違う入力を確かめ、`python3 -m unittest test_node_graph_check -q` で通っている。規則 6（出口が head か）は G2 で扱う。

## 7. G2 の実装結果

直列の DSL から学習の cfg への変換は `core/cmd/mods/train/node_graph_compile.py` の `compile_graph` として実装した。まず `check_graph` で検査し、問題や形式の違い（入口が embed でない、出口が head でない、block の arch の混在、arch の未知、dim の欠落）は ValueError にする。出力は arch・d_model（block の dim）・n_layer（block の数）を必ず持ち、block の n_head が指定されていれば n_head も持つ。head の vocab は学習の tokenizer で決まるので cfg に写さない。試験は `core/cmd/mods/train/test_node_graph_compile.py` の 9 件で、`python3 -m unittest test_node_graph_compile test_node_graph_check -q` で 22 件が通っている。trainer.py と serve_main.py には未接続（配線は別の作業で行う）。

## 画面での DSL 編集

画面（G3）では、節と接続の一覧に加えて、DSL の文字を直接編集して適用できます。

- 表示: 「DSL を見る」で、編集中の graph を `graph_editor.js` の `toDsl` の結果（JSON）として欄に出します。
- 適用: 「DSL を適用」で、欄の文字を `graph_panel.js` の `applyDslText` に渡します。読み取りには `graph_editor.js` の `fromDsl` を使い、節の id の重複、接続の端点の欠落、循環を順に確かめます。
- 失敗: どの検査でも失敗したら、編集中の graph は変わりません。理由（日本語）は一覧の先頭に出します。
- 節の追加: 「節の種類」の一覧（`KINDS`）から選んで「ノードを追加」します。未知の種類は `addNode` が拒否します。

新しい DSL の形は作っていません。通信はせず、学習の送信に使うのは従来どおり `LearnGraph.draft()` の値だけです。試験は `tools/gui/test_graph_dsl_screen.js` で、適用の成功、適用の失敗（graph が変わらないこと）、節の追加を確かめます。
