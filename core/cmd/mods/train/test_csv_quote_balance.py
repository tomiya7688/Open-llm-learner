#!/usr/bin/env python3
# csv_quote_balance の試験（正常・壊れた入力・空の入力）。標準ライブラリの unittest のみ使う。

import unittest

from csv_quote_balance import csv_quote_balance


class TestCsvQuoteBalance(unittest.TestCase):
    # 正常: 引用符が全て閉じていれば ok で open_line は None
    def test_normal_closed(self):
        r = csv_quote_balance('a,b\n"x,y",z')
        self.assertEqual(r, {"ok": True, "open_line": None})

    # 正常: 「""」は引用符 1 つとして扱う
    def test_doubled_quote_is_escape(self):
        r = csv_quote_balance('"he said ""hi""",1')
        self.assertEqual(r, {"ok": True, "open_line": None})

    # 壊れた入力: 閉じていない引用符を開いた行番号を返す（引用の中の改行を跨いでも同じ行）
    def test_broken_open_line(self):
        r = csv_quote_balance('a,b\n"x,y,z\nc,d')
        self.assertEqual(r, {"ok": False, "open_line": 2})

    # 空の入力: 空文字列と空白だけの文字列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            csv_quote_balance("")
        with self.assertRaises(ValueError):
            csv_quote_balance(" \n")

    # 型の誤り: 文字列でなければ TypeError
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            csv_quote_balance(None)


if __name__ == "__main__":
    unittest.main()
