#!/usr/bin/env python3
# latex_math_delimiter_check の試験（正常・壊れた入力・空の入力）。標準ライブラリの unittest のみ使う。

import unittest

from latex_math_delimiter_check import latex_math_delimiter_check


class TestLatexMathDelimiterCheck(unittest.TestCase):
    # 正常: $ と $$ が対応していれば ok になる
    def test_normal_pairs(self):
        r = latex_math_delimiter_check("$a+b$ and $$x^2$$")
        self.assertEqual(r, {"ok": True, "open_count": 2, "close_count": 2})

    # 壊れた入力: 閉じていない $ は ok にならず、開きの数が閉じより多くなる
    def test_broken_unclosed(self):
        r = latex_math_delimiter_check("価格は $5 だけ")
        self.assertFalse(r["ok"])
        self.assertEqual(r["open_count"], 1)
        self.assertEqual(r["close_count"], 0)

    # 正常: \$ は区切りとして数えない
    def test_escaped_dollar_ignored(self):
        r = latex_math_delimiter_check(r"\$5 and $x$")
        self.assertEqual(r, {"ok": True, "open_count": 1, "close_count": 1})

    # 空の入力: 空文字列と空白だけの文字列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            latex_math_delimiter_check("")
        with self.assertRaises(ValueError):
            latex_math_delimiter_check("   ")

    # 型の誤り: 文字列でなければ TypeError
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            latex_math_delimiter_check(["$"])


if __name__ == "__main__":
    unittest.main()
