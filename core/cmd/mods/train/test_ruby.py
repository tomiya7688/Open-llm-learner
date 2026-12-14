#!/usr/bin/env python3
# ふりがな（ルビ）の表示（U2001）の試験: 基本の変換、エスケープ、括弧の不一致、空の入力。
# {"責務":{"RubyTest":"to_ruby_html が「漢字(かな)」を <ruby> にし、他の文字をエスケープして残すことを確かめる"},
#  "処理":["基本の組を <ruby> に変えることを確かめる","HTML の特殊文字をエスケープすることを確かめる","括弧が不一致の時はそのまま残ることを確かめる","空の入力は空の文字列になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruby  # noqa: E402


class RubyTest(unittest.TestCase):
    # {"責務":{"RubyTest":"ふりがな変換の試験"},"処理":["基本・エスケープ・括弧の不一致・空を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_basic_ruby(self):
        # {"責務":{"test_basic_ruby":"「漢字(かな)」が <ruby> に変わることを確かめる"},"処理":["一組の変換を確かめる","二組と前後の文字を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(
            ruby.to_ruby_html("漢字(かんじ)"),
            "<ruby>漢字<rp>(</rp><rt>かんじ</rt><rp>)</rp></ruby>",
        )
        self.assertEqual(
            ruby.to_ruby_html("日本語(にほんご)を学ぶ"),
            "<ruby>日本語<rp>(</rp><rt>にほんご</rt><rp>)</rp></ruby>を学ぶ",
        )
        self.assertEqual(
            ruby.to_ruby_html("東京(とうきょう)と大阪(おおさか)"),
            "<ruby>東京<rp>(</rp><rt>とうきょう</rt><rp>)</rp></ruby>と"
            "<ruby>大阪<rp>(</rp><rt>おおさか</rt><rp>)</rp></ruby>",
        )

    def test_escapes_html_characters(self):
        # {"責務":{"test_escapes_html_characters":"本文の HTML 特殊文字がエスケープされることを確かめる"},"処理":["タグの文字を含む本文を変換する","ルビの外と中の両方を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        out = ruby.to_ruby_html('<script>alert("x")</script>&')
        self.assertEqual(out, "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;&amp;")
        out = ruby.to_ruby_html("<b>漢字(かんじ)</b>")
        self.assertEqual(
            out,
            "&lt;b&gt;<ruby>漢字<rp>(</rp><rt>かんじ</rt><rp>)</rp></ruby>&lt;/b&gt;",
        )

    def test_unmatched_parentheses_are_kept(self):
        # {"責務":{"test_unmatched_parentheses_are_kept":"括弧が不一致の形はルビにせず、そのまま残すことを確かめる"},"処理":["閉じ括弧が無い形","開き括弧が無い形","仮名以外が入る形"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(ruby.to_ruby_html("漢字(かんじ"), "漢字(かんじ")
        self.assertEqual(ruby.to_ruby_html("漢字かんじ)"), "漢字かんじ)")
        self.assertEqual(ruby.to_ruby_html("(かんじ)"), "(かんじ)")
        self.assertEqual(ruby.to_ruby_html("漢字()"), "漢字()")

    def test_empty_input(self):
        # {"責務":{"test_empty_input":"空の入力が空の文字列になることを確かめる"},"処理":["空文字列を変換する"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(ruby.to_ruby_html(""), "")

    def test_non_string_is_rejected(self):
        # {"責務":{"test_non_string_is_rejected":"文字列でない入力が TypeError になることを確かめる"},"処理":["None を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(TypeError):
            ruby.to_ruby_html(None)


if __name__ == "__main__":
    unittest.main()
