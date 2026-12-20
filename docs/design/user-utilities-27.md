# 利用者の機能の配線（第二十六陣）: 既存の純粋関数を配信 op に配線する

> 目的: 既に実装済みの純粋関数（チャットの書き出し・文書の検索・データの分割・CSV の判定・対訳の検査・重複の検査・日付の書式・データの正規化）を、配信 op から呼べるようにする。関数の中身は変えない。
> 状態: 設計中（W57〜W64）
> 最終確認日: 2026-12-20

## 方針

- 各項目は wire_<名前>.py（OP_NAME と run(params)）と test_wire_<名前>.py で配線する。
- 入力の誤りは TypeError・ValueError で返し、配信側で trainer.InputError に変える（assist_ops14 と同じ形）。
- 学習の状態には触れない。読むだけ・計算するだけの op にする。

## 対象

| ID | 配信 op | 元の純粋関数 | 利用者の用途 |
| --- | --- | --- | --- |
| W57 | utility_chat_export_op | chat_export.to_markdown | チャットの履歴を Markdown にする |
| W58 | utility_doc_search_op | doc_search.search | 文書の一覧から語句を探す |
| W59 | utility_dataset_split_op | dataset_split（比率の検査と分割） | 学習用と検証用の分け方を決める |
| W60 | utility_csv_profile_op | csv_profile.profile_csv | CSV の列の型と欠損を調べる |
| W61 | utility_bilingual_pair_op | bilingual_pair_check.bilingual_pair_check | 対訳の組の抜け・ずれを調べる |
| W62 | utility_dedupe_check_op | dedupe_check（重複の検査） | 近い重複の文を見つける |
| W63 | utility_date_format_ja_op | date_format_ja.format_date_ja | 日付を和風の書式にする |
| W64 | utility_dataset_normalize_op | dataset_normalize.normalize_lines | 行の正規化と重複除去をする |
