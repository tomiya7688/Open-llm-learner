# 構造化言語と言語特化の学習

> 目的: 文章だけでなく、JSON・XML・表・LaTeX・コードなどの構造化言語を、構造を壊さずに学習させる。さらに、日本語・英語・コードなど言語や文字種ごとに、語彙や前処理を特化させた学習を可能にする。
> 状態: 設計中
> 最終確認日: 2026-12-18

## 1. 考え方

- 構造化言語は、括弧・タグ・区切り・行と列の対応が正しいことが意味を持つ。学習データの前処理で、その対応を検査し、壊れた例を分ける。
- 言語特化は、文字種（ひらがな・カタカナ・漢字・ラテン文字・記号など）の割合で言語を判定し、判定結果に応じて前処理と語彙の作り方を選ぶ。
- どちらも、外部接続やモデルの重みを使わない純粋な関数として先に作る。学習ループへの配線は、次の単位で行う。

## 2. 利用者が使う場面

- 利用者が JSON の応答や表のデータで、自分専用の言語モデルを作りたい（壊れた JSON を学習に入れないため、構造の検査が要る）。
- 日本語だけ、または英語とコードの混在で、言語ごとの配分を決めたい。
- 文字種の割合を見て、どの言語パックを使うかを自動で決めたい。

## 3. 機能の一覧（純粋な関数）

| 関数 | 入力 | 戻り値 | 目的 |
| --- | --- | --- | --- |
| detect_structured_format | 文字列 | 形式名（json・xml・csv・markdown_table・latex・code・plain） | 形式の判定 |
| bracket_balance_check | 文字列 | 対応の結果と最初の不一致の位置 | 括弧の対応検査 |
| xml_tag_balance | 文字列 | 開始と終了の対応の結果 | XML・HTML のタグ検査 |
| csv_column_consistency | 文字列 | 各行の列数と一貫性の結果 | CSV の列数検査 |
| markdown_table_check | 文字列 | 表の行数と列数の結果 | Markdown 表の検査 |
| latex_env_balance | 文字列 | 環境の begin と end の対応 | LaTeX の環境検査 |
| json_depth_stats | JSON 値 | 最大の深さと要素数 | JSON の構造の統計 |
| json_structure_tokens | JSON 値 | 構造記号の列（{ [ : , など） | 構造だけを取り出す |
| close_brackets_suffix | 文字列（途中まで） | 足りない閉じ括弧の文字列 | 生成の補完の検査 |
| script_ratio | 文字列 | 文字種ごとの割合（辞書） | 文字種の割合 |
| detect_language_family | 文字列 | ja・en・mixed・code・other | 言語の大まかな判定 |
| normalize_text_for_training | 文字列 | NFKC 正規化・空白整理後の文字列 | 学習前の正規化 |
| validate_language_pack | 辞書 | 不足の項目の一覧 | 言語パックの形の検査 |
| language_mix_plan | 言語ごとの件数の辞書・総数・最小割合 | 言語ごとの件数の配分 | 言語の配分計画 |
| utf8_bytes_per_char | 文字列 | 文字種ごとの平均バイト数 | 言語別のトークン量の見積もり |
| code_token_split | 文字列 | 識別子・記号・空白の列 | 簡易の字句分割 |
| is_valid_json_text | 文字列 | 真偽値 | JSON として読めるかの検査 |
| mixed_script_warning | 文字列 | 警告の有無と理由 | 文字種の混在の警告 |
| code_fence_extract | Markdown の文字列 | コードブロックの（言語名, 本文）の列 | Markdown からコードを取り出す |
| json_canonical_text | JSON 値 | キーを並べ替えた正規の JSON 文字列 | 同じ内容の JSON を一つの形にする |
| xml_special_char_check | 文字列 | 生の & や < の位置の一覧 | XML として壊れる文字の検査 |
| language_pack_defaults | 言語名 | 既定の言語パック（文字種・前処理・語彙の方針） | 日本語・英語・コードの既定値 |
| structure_vocab_list | 形式名 | 構造記号の一覧（順番つき） | 構造トークンの語彙の元 |
| script_run_split | 文字列 | 文字種が連続する区間の列（文字種名, 文字列） | 言語の切れ目の確認 |
| document_structure_summary | 文字列 | 形式・括弧の結果・行数・文字種の要約（辞書） | 学習前の文書の一覧表示 |

## 4. 判断の基準

- 形式の判定は、先頭の文字と検査の結果で決める。判定できない時は plain を返す。
- 括弧の検査は、文字列リテラルの中の括弧を数えない（引用符の中は無視する）。
- 言語の判定の割合は、ひらがな・カタカナ・漢字・ラテン文字・数字・記号を数えて決める。コードは、記号の割合が高い時に code とする。
- 数値の入力は、bool と NaN を拒否する。

## 5. 試験の方針

- 各関数は、正常な例、壊れた例、空の入力の 3 点を確かめる。
- 壊れた入力は ValueError を出すか、結果の辞書で不一致を返す（関数ごとに設計節で決める）。

## 6. 第二陣（構造の検査と学習前の整形）

利用者が学習前に文書を確かめて直せるように、第一陣の判定を補う関数を追加します。すべて純粋な関数で、ファイル・ネットワーク・画面には触れません。戻り値は辞書、不正な入力は ValueError、非文字列は TypeError とします。

| 関数 | 入力 | 戻り値 | 用途 |
| --- | --- | --- | --- |
| json_pretty_print_check | 文字列 | {ok, indent_style, issues} | JSON の字下げが揃っているかの確認 |
| xml_attribute_quote_check | 文字列 | {ok, unquoted} | XML 属性の引用符の抜け |
| markdown_heading_outline | 文字列 | {outline, skipped} | 見出しの階層と飛び |
| latex_math_delimiter_check | 文字列 | {ok, open_count, close_count} | $ と $$ の対応 |
| csv_quote_balance | 文字列 | {ok, open_line} | CSV の引用符の閉じ忘れ |
| language_pack_merge | 辞書の列 | {merged, conflicts} | 言語パックの統合 |
| script_codepoint_range_table | 文字列 | {ranges} | 文字の Unicode 範囲の表 |
| text_length_bucket | 文字列 | {bucket, chars} | 文字数の区分（短・中・長） |
| structure_token_budget | 文字列, 上限 | {fits, estimated_tokens} | 学習の長さの上限に収まるか |
| code_comment_strip | 文字列, 言語名 | {text, removed} | コードの注釈の除去 |
| json_key_order_check | 文字列 | {ok, unsorted_keys} | JSON のキーの並び |
| markdown_link_check | 文字列 | {ok, empty_targets} | Markdown リンクの空の参照 |
| xml_declaration_check | 文字列 | {ok, has_declaration} | XML 宣言の有無 |
| bilingual_pair_check | 対訳の列 | {ok, mismatched} | 対訳の行数の一致 |
| text_script_summary | 文字列 | {dominant, counts} | 文字種の優勢の要約 |

- 試験は第一陣と同じく、正常・壊れた入力・空の入力の 3 点を確かめます。
- 具体値（閾値・区分の境界）は各モジュール先頭に「判断」の 1 行で書きます。
