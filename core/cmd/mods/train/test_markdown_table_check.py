#!/usr/bin/env python3
# Markdown の表の検査（U3107）の試験: 表の判定、列数の数え方、行番号、コードブロック、拒否を確かめる。
# {"責務":{"MarkdownTableCheckTest":"check_markdown_tables の振る舞いを確かめる"},
#  "処理":["列数が合う表は空の一覧になることを確かめる","食い違う行を行番号つきで返すことを確かめる","表と判定しない場合を確かめる","コードブロックの中を読まないことを確かめる","文字列以外を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import markdown_table_check  # noqa: E402


class MarkdownTableCheckTest(unittest.TestCase):
    # {"責務":{"MarkdownTableCheckTest":"Markdown の表の検査の試験"},"処理":["表の判定と列数の食い違いを確かめる","コードブロックと拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_consistent_table_has_no_problems(self):
        # {"責務":{"test_consistent_table_has_no_problems":"列数が合う表は報告がないことを確かめる"},"処理":["二列の表で空の一覧になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_mismatched_rows_reported_with_line_numbers(self):
        # {"責務":{"test_mismatched_rows_reported_with_line_numbers":"列数が違う行を行番号つきで報告することを確かめる"},"処理":["三列の行と一列の行が二列の表で報告されることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n|---|---|\n| 1 | 2 | 3 |\n| 4 |\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [
                {"line": 3, "expected": 2, "actual": 3},
                {"line": 4, "expected": 2, "actual": 1},
            ],
        )

    def test_pipes_at_ends_are_optional(self):
        # {"責務":{"test_pipes_at_ends_are_optional":"先頭と末尾の「|」が無くても列数を正しく数えることを確かめる"},"処理":["末尾の「|」が無い表で列数を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "a | b\n--|--\n1 | 2\n1 | 2 | 3\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [{"line": 4, "expected": 2, "actual": 3}],
        )

    def test_whitespace_around_cells_is_ignored(self):
        # {"責務":{"test_whitespace_around_cells_is_ignored":"セルの前後の空白で列数が変わらないことを確かめる"},"処理":["空白が多い行でも列数が合うことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "|  a  |  b  |\n| :-- | --: |\n|   1   |   2   |  \n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_alignment_colons_are_separator(self):
        # {"責務":{"test_alignment_colons_are_separator":"コロンを含む区切り行を区切りと判定することを確かめる"},"処理":["左寄せと右寄せの区切りで表として検査されることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n|:--|--:|\n| 1 | 2 | 3 |\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [{"line": 3, "expected": 2, "actual": 3}],
        )

    def test_no_separator_means_not_a_table(self):
        # {"責務":{"test_no_separator_means_not_a_table":"二行目が区切り行でなければ表としないことを確かめる"},"処理":["二行目が通常の行の場合は報告しないことを確かめる","「-」の無い区切りも表としないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n| x | y |\n| 1 | 2 | 3 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])
        md2 = "| a | b |\n| : | : |\n| 1 | 2 | 3 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md2), [])

    def test_header_without_rows_is_not_reported(self):
        # {"責務":{"test_header_without_rows_is_not_reported":"行が無い表は報告がないことを確かめる"},"処理":["ヘッダーと区切りだけの表で空の一覧になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n|---|---|\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_rows_end_at_line_without_pipe(self):
        # {"責務":{"test_rows_end_at_line_without_pipe":"「|」を含まない行で表が終わることを確かめる"},"処理":["空行の後の「|」行は前の表の行としないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a | b |\n|---|---|\n| 1 | 2 |\n\n| 3 | 4 | 5 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_code_block_is_not_read(self):
        # {"責務":{"test_code_block_is_not_read":"コードブロックの中の表らしい行を読まないことを確かめる"},"処理":["``` の中の食い違う表が報告されないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "```\n| a | b |\n|---|---|\n| 1 | 2 | 3 |\n```\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_table_after_code_block_is_checked(self):
        # {"責務":{"test_table_after_code_block_is_checked":"コードブロックの後の表は行番号を正しく数えて検査することを確かめる"},"処理":["コードブロックの後の食い違う行の行番号を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "```\nx\n```\n| a | b |\n|---|---|\n| 1 |\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [{"line": 6, "expected": 2, "actual": 1}],
        )

    def test_multiple_tables_each_checked(self):
        # {"責務":{"test_multiple_tables_each_checked":"複数の表をそれぞれ検査することを確かめる"},"処理":["二つの表の食い違う行が両方報告されることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        md = "| a |\n|---|\n| 1 | 2 |\n\n文\n\n| x | y |\n|---|---|\n| 1 |\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [
                {"line": 3, "expected": 1, "actual": 2},
                {"line": 9, "expected": 2, "actual": 1},
            ],
        )

    def test_empty_text_has_no_problems(self):
        # {"責務":{"test_empty_text_has_no_problems":"空の文字列は報告がないことを確かめる"},"処理":["空文字列で空の一覧になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(markdown_table_check.check_markdown_tables(""), [])

    def test_rejects_non_string(self):
        # {"責務":{"test_rejects_non_string":"文字列以外を ValueError で拒否することを確かめる"},"処理":["None・バイト列・数を渡して ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (None, b"| a |", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    markdown_table_check.check_markdown_tables(bad)


    def test_table_without_separator_three_rows_no_report(self):
        # 区切り行が一つも無い「|」の行は表とみなさず、列数が違っても報告しないことを確かめる
        md = "| a | b |\n| 1 | 2 | 3 |\n| 4 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_missing_end_pipes_mismatch_reported(self):
        # 末尾の「|」が無い表でも列数を比べ、食い違う行を行番号つきで報告することを確かめる
        md = "| a | b\n|---|---\n| 1 | 2 | 3\n"
        self.assertEqual(
            markdown_table_check.check_markdown_tables(md),
            [{"line": 3, "expected": 2, "actual": 3}],
        )

    def test_code_fence_with_info_string_is_not_read(self):
        # 言語名つきの ``` の中の表らしい行も読まないことを確かめる
        md = "```markdown\n| a |\n|---|\n| 1 | 2 |\n```\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])

    def test_five_column_consistent_table_has_no_problems(self):
        # 五列の表（左・中央・右寄せの区切りを含む）で列数が揃っていれば報告がないことを確かめる
        md = "| a | b | c | d | e |\n|:-|:-:|-|-|--:|\n| 1 | 2 | 3 | 4 | 5 |\n| 6 | 7 | 8 | 9 | 0 |\n"
        self.assertEqual(markdown_table_check.check_markdown_tables(md), [])


# {"責務":{"MarkdownTableCheckTest":"markdown_table_check（表ごとの行数と列数）の正常・壊れた・空の入力を試験する"}}
class MarkdownTableCheckTest(unittest.TestCase):

    # 正常な例: 列数の揃った表は一致、行数はデータ行の数（ヘッダーと区切りを除く）
    def test_consistent_table_is_match(self):
        result = markdown_table_check.markdown_table_check("| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n")
        self.assertEqual(result["判定"], "一致")
        self.assertEqual(result["表数"], 1)
        self.assertEqual(result["表"][0], {"開始行": 1, "行数": 2, "列数": 2, "不一致": []})

    # 壊れた例: 列数の違うデータ行は行番号つきで不一致
    def test_short_row_is_mismatch(self):
        result = markdown_table_check.markdown_table_check("| a | b |\n|---|---|\n| 1 |\n")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["表"][0]["不一致"], [{"行": 3, "列数": 1}])

    # 表が無い文字列は表なし
    def test_no_table_is_table_absent(self):
        result = markdown_table_check.markdown_table_check("ただの文章です")
        self.assertEqual(result, {"判定": "表なし", "表数": 0, "表": [], "理由": "表が無い"})

    # 空の入力は表なし
    def test_empty_input_is_table_absent(self):
        self.assertEqual(markdown_table_check.markdown_table_check("")["判定"], "表なし")

    # 不正な型は ValueError
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            markdown_table_check.markdown_table_check(None)


if __name__ == "__main__":
    unittest.main()
