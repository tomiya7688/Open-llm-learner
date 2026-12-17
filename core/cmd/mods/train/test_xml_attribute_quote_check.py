#!/usr/bin/env python3
# xml_attribute_quote_check の試験（正常・壊れた入力・空の入力）。標準ライブラリの unittest のみ使う。

import unittest

from xml_attribute_quote_check import xml_attribute_quote_check


class TestXmlAttributeQuoteCheck(unittest.TestCase):
    # 正常: 引用符で囲まれた属性だけなら ok になる
    def test_normal_quoted(self):
        r = xml_attribute_quote_check("<a x=\"1\" y='2'><b c=\"3\"/></a>")
        self.assertTrue(r["ok"])
        self.assertEqual(r["unquoted"], [])

    # 壊れた入力: 引用符の無い属性値を名前つきで列挙する
    def test_broken_unquoted_listed(self):
        r = xml_attribute_quote_check('<a x=1 y="2"><b c=3/></a>')
        self.assertFalse(r["ok"])
        names = [item["属性"] for item in r["unquoted"]]
        self.assertEqual(names, ["x", "c"])
        self.assertEqual(r["unquoted"][0]["値"], "1")

    # 正常: 注釈の中のタグは数えない
    def test_comment_is_ignored(self):
        r = xml_attribute_quote_check('<!-- <a x=1> --><a y="2"/>')
        self.assertTrue(r["ok"])

    # 空の入力: 空文字列と空白だけの文字列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            xml_attribute_quote_check("")
        with self.assertRaises(ValueError):
            xml_attribute_quote_check("  \n ")

    # 型の誤り: 文字列でなければ TypeError
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            xml_attribute_quote_check(123)


if __name__ == "__main__":
    unittest.main()
