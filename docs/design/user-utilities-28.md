# 利用者の機能の配線（第二十七陣）: 未配線の純粋関数を配信 op に配線する

> 目的: 第二十六陣までに配線していない純粋関数を、配信 op から呼べるようにする。関数の中身は変えない。
> 状態: 設計中（W65〜W90）
> 最終確認日: 2026-12-20

## 方針

- 各項目は wire_<名前>.py（OP_NAME と run(params)）と test_wire_<名前>.py で配線する。
- 入力の誤りは TypeError・ValueError で返し、配信側で trainer.InputError に変える。
- 学習の状態には触れない。読むだけ・計算するだけの op にする。

## 対象

| ID | 元の関数 | 利用者の用途 |
| --- | --- | --- |
| W65 | code_comment_strip.code_comment_strip(text, language) | コードのコメントを外す |
| W66 | csv_quote_balance.csv_quote_balance(text) | CSV の引用符の対応を検査する |
| W67 | detect_structured_format.detect_structured_format(text) | 入力の構造化形式（JSON・YAML・CSV など）を判定する |
| W68 | decision_extract.extract_decisions(lines, markers) | 議事録から決定事項を抜き出す |
| W69 | doc_diff.diff_lines(old, new) | 文書の差分を行単位で示す |
| W70 | bracket_balance_check.bracket_balance_check(text) | 括弧の対応を検査する |
| W71 | data_contamination.find_duplicates(texts) | 学習データと検証データの重複を検出する |
| W72 | char_split.split_chars(text) | 文字の分割と一覧を作る |
| W73 | close_brackets_suffix.close_brackets_suffix(text) | 途中で切れた括弧を閉じる |
| W74 | code_fence_extract.code_fence_extract(markdown) | Markdown のコードブロックを取り出す |
| W75 | code_token_split.code_token_split(text) | コードを識別子単位に分割する |
| W76 | csv_column_consistency.csv_column_consistency(text, delimiter) | CSV の列数のばらつきを調べる |
| W77 | document_structure_summary.document_structure_summary(text) | 文書の見出し構造を要約する |
| W78 | curriculum_order.curriculum_order(texts) | 学習データを易しい順に並べる |
| W79 | daily_totals.daily_totals(rows) | 日次の集計を作る |
| W80 | child_terms.find_child_terms(text, terms) | 子供向けの語句を見つける |
| W81 | unchecked_items.unchecked_items(items, checked) | 未確認の項目を一覧にする |
| W82 | unread_members.unread_members(roster, read) | 未読の人を一覧にする |
| W83 | token_window_split.split_token_windows(token_ids, window, stride) | トークン列を窓に分ける |
| W84 | trim_context.trim_context(messages, budget_tokens) | チャットの文脈を予算内に収める |
| W85 | split_bill.split_bill(total, people, mode, unit) | 割り勘の金額を計算する |
| W86 | dms_to_decimal.dms_to_decimal(degrees, minutes, seconds, hemisphere) | 度分秒を十進の座標にする |
| W87 | to_standard.to_standard(text, region) | 地域の表記を標準の表記にそろえる |
| W88 | list_format_names.list_format_names() | 対応する文書形式の名前を一覧にする |
| W89 | iter_lines.iter_lines(path, encoding) | 大きなテキストを一行ずつ読む |
| W90 | external_send_warning.external_send_warning(active_settings) | 外部への送信の警告を出す |
| W91 | classify_char.classify_char(ch) | 文字の種類（かな・漢字など）を判定する |

| W92 | xml_tag_balance.xml_tag_balance(text) | XML のタグの対応を検査する |
| W93 | latex_math_delimiter_check.latex_math_delimiter_check(text) | 数式の区切りの対応を検査する |
| W94 | neo_chat_history_count_check.neo_chat_history_count_check(count) | チャット履歴の件数の上限を検査する |
