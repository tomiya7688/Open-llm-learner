#!/usr/bin/env python3
# 雛形の本文の段落分けの試験（第十四陣・U4144）: template_paragraphs.template_paragraphs が、段落の分け方・空白の除去・未知の雛形の拒否を設計どおりに扱うことを確かめる。
# {"責務":{"TemplateParagraphsR14Test":"template_paragraphs が、設計の全項目どおりに動くことを確かめる"},
#  "処理":["実在の雛形で段落の数と内容を確かめる","空行で区切られ、前後の空白が取り除かれ、空の段落が無いことを確かめる","未知の雛形と文字列でない名前を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_paragraphs  # noqa: E402
import templates  # noqa: E402


class TemplateParagraphsR14Test(unittest.TestCase):
    # {"責務":{"TemplateParagraphsR14Test":"雛形の段落分けの試験"},"処理":["U4144 の各項目を個別に確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    # 実在の雛形（お礼状）が、空行の位置どおりの段落になることを確かめる
    def test_real_template_splits_on_blank_lines(self):
        out = template_paragraphs.template_paragraphs("お礼状")
        self.assertEqual(
            out,
            ["{宛名} 様", "{挨拶}", "{本文}", "{結びの言葉}", "{日付}\n{差出人}"],
        )

    # 段落の前後の空白（空白・タブ・全角空白）が取り除かれることを確かめる
    def test_strips_surrounding_whitespace(self):
        fake = {"試験用": {"body": "  前の段落  \n\n\t次の段落　\n \n 最後 "}}
        with mock.patch.object(templates, "TEMPLATES", fake):
            out = template_paragraphs.template_paragraphs("試験用")
        self.assertEqual(out, ["前の段落", "次の段落", "最後"])

    # 空白だけの行で区切られ、空の段落は含まれないことを確かめる
    def test_blank_line_with_spaces_and_no_empty_paragraphs(self):
        fake = {"試験用": {"body": "一\n   \n\n\n二\n　\n三\n"}}
        with mock.patch.object(templates, "TEMPLATES", fake):
            out = template_paragraphs.template_paragraphs("試験用")
        self.assertEqual(out, ["一", "二", "三"])

    # 段落が一つの本文は、その一つだけの一覧になることを確かめる
    def test_single_paragraph(self):
        fake = {"試験用": {"body": "一行だけ\n"}}
        with mock.patch.object(templates, "TEMPLATES", fake):
            self.assertEqual(template_paragraphs.template_paragraphs("試験用"), ["一行だけ"])

    # 未知の雛形の名前は ValueError になることを確かめる
    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            template_paragraphs.template_paragraphs("存在しない雛形")

    # 文字列でない名前は ValueError になることを確かめる
    def test_non_string_name_raises(self):
        with self.assertRaises(ValueError):
            template_paragraphs.template_paragraphs(None)


if __name__ == "__main__":
    unittest.main()
