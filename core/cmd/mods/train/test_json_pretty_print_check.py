#!/usr/bin/env python3
# json_pretty_print_check の試験（正常・壊れた入力・空の入力）。標準ライブラリの unittest のみ使う。

import unittest

from json_pretty_print_check import json_pretty_print_check


class TestJsonPrettyPrintCheck(unittest.TestCase):
    # 正常: 字下げが揃ったスペース字下げの JSON は ok になる
    def test_normal_space_indent(self):
        r = json_pretty_print_check('{\n  "a": [\n    1\n  ]\n}')
        self.assertTrue(r["ok"])
        self.assertEqual(r["indent_style"], "space")
        self.assertEqual(r["issues"], [])

    # 正常: タブ字下げの JSON は tab として ok になる
    def test_normal_tab_indent(self):
        r = json_pretty_print_check('{\n\t"a": 1\n}')
        self.assertTrue(r["ok"])
        self.assertEqual(r["indent_style"], "tab")

    # 正常: 1 行の圧縮された JSON は字下げ無しで ok になる
    def test_normal_single_line(self):
        r = json_pretty_print_check('{"a":1}')
        self.assertTrue(r["ok"])
        self.assertIsNone(r["indent_style"])

    # 壊れた入力: 途中の行の字下げが揃っていなければ、その行が issues に入る
    def test_broken_indent_reported(self):
        r = json_pretty_print_check('{\n  "a": 1,\n     "b": 2\n}')
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["issues"]), 1)
        self.assertEqual(r["issues"][0]["行"], 3)
        self.assertEqual(r["issues"][0]["期待"], "  ")
        self.assertEqual(r["issues"][0]["実際"], "     ")

    # 壊れた入力: 字下げの無い複数行の JSON は不揃いとして報告する
    def test_multiline_without_indent_is_issue(self):
        r = json_pretty_print_check('{\n"a": 1\n}')
        self.assertFalse(r["ok"])
        self.assertEqual(r["issues"][0]["行"], 2)

    # 壊れた入力: JSON として不正なら ValueError
    def test_invalid_json_raises(self):
        with self.assertRaises(ValueError):
            json_pretty_print_check('{"a": }')

    # 空の入力: 空文字列と空白だけの文字列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            json_pretty_print_check("")
        with self.assertRaises(ValueError):
            json_pretty_print_check("   ")

    # 型の誤り: 文字列でなければ TypeError
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            json_pretty_print_check(None)


if __name__ == "__main__":
    unittest.main()
