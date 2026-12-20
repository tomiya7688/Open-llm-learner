"""markdown_check.check_markdown の単体試験。"""

import unittest

from markdown_check import check_markdown


class CheckMarkdownTest(unittest.TestCase):
    # 正常: 閉じたコードブロックと列数の揃った表は、エラーなしで ok になる。
    def test_ok_for_closed_fence_and_consistent_table(self):
        text = "説明\n```python\nprint(1)\n```\n| a | b |\n| - | - |\n| 1 | 2 |\n"
        result = check_markdown(text)
        self.assertEqual(result, {"ok": True, "errors": []})

    # 異常: 行頭の ``` が奇数なら、コードブロック未閉のエラーになる。
    def test_reports_unclosed_code_block(self):
        text = "前置き\n```python\nprint(1)\n"
        result = check_markdown(text)
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], ["コードブロックが閉じていません"])

    # 異常: 表の列数が先頭行と違う行を、行番号（1 始まり）つきで列挙する。
    def test_reports_table_column_mismatch_with_line_numbers(self):
        text = "| a | b |\n| - | - |\n| 1 | 2 | 3 |\n| 4 | 5 |\n| 6 |\n"
        result = check_markdown(text)
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["errors"],
            ["表の列数が合いません（行 3）", "表の列数が合いません（行 5）"],
        )

    # 境界: 空文字は検査対象が無いのでエラーなしになる。
    def test_empty_string_is_ok(self):
        self.assertEqual(check_markdown(""), {"ok": True, "errors": []})

    # 異常: str 以外を渡すと ValueError になる。
    def test_non_str_raises_value_error(self):
        for bad in (None, 1, b"| a |", ["| a |"]):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    check_markdown(bad)

    # 境界: コードブロック内の | 行は表として検査しない。
    def test_table_like_lines_inside_code_block_are_ignored(self):
        text = "```\n| a | b |\n| 1 |\n```\n"
        result = check_markdown(text)
        self.assertEqual(result, {"ok": True, "errors": []})


if __name__ == "__main__":
    unittest.main()
