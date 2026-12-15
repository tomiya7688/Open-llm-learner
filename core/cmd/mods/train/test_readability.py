#!/usr/bin/env python3
# 文章の読みやすさの指標（U3106）の試験: 文の分け方、字数、割合、丸め、空の文章、拒否を確かめる。
# {"責務":{"ReadabilityTest":"readability_stats の振る舞いを確かめる"},
#  "処理":["文の数と字数を確かめる","漢字とカタカナの割合と丸めを確かめる","空の文章と空白だけの文章を確かめる","文字列以外を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import readability  # noqa: E402


class ReadabilityTest(unittest.TestCase):
    # {"責務":{"ReadabilityTest":"文章の読みやすさの指標の試験"},"処理":["句点ごとの文の数と字数を確かめる","割合と丸めを確かめる","空や拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_two_sentences_counts_and_ratios(self):
        # {"責務":{"test_two_sentences_counts_and_ratios":"二つの文の文数・平均・最長・漢字の割合を確かめる"},"処理":["今日は晴れ（5 字）と明日は雨（4 字）で確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("今日は晴れ。明日は雨。")
        self.assertEqual(got["sentences"], 2)
        self.assertEqual(got["avg_chars"], 4.5)
        self.assertEqual(got["max_chars"], 5)
        # 全字数 11（句点を含む）、漢字 6 字
        self.assertEqual(got["kanji_ratio"], round(6 / 11, 2))
        self.assertEqual(got["katakana_ratio"], 0.0)

    def test_katakana_ratio(self):
        # {"責務":{"test_katakana_ratio":"カタカナの割合を確かめる"},"処理":["カタカナ 4 字と句点 1 字で 0.8 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("カタカナ。")
        self.assertEqual(got["katakana_ratio"], 0.8)
        self.assertEqual(got["kanji_ratio"], 0.0)
        self.assertEqual(got["sentences"], 1)

    def test_fullwidth_and_halfwidth_separators(self):
        # {"責務":{"test_fullwidth_and_halfwidth_separators":"全角と半角の区切りで文が分かれることを確かめる"},"処理":["。．. の三つで分けると三文になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("A.B．C。")
        self.assertEqual(got["sentences"], 3)
        self.assertEqual(got["max_chars"], 1)
        self.assertEqual(got["avg_chars"], 1.0)

    def test_blank_sentences_are_not_counted(self):
        # {"責務":{"test_blank_sentences_are_not_counted":"空白だけの文を数えないことを確かめる"},"処理":["句点だけの文と空白だけの文を入れて文数が 0 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("。。 。")
        self.assertEqual(got["sentences"], 0)
        self.assertEqual(got["avg_chars"], 0.0)
        self.assertEqual(got["max_chars"], 0)
        self.assertEqual(got["kanji_ratio"], 0.0)

    def test_whitespace_is_excluded_from_chars(self):
        # {"責務":{"test_whitespace_is_excluded_from_chars":"空白を字数に入れないことを確かめる"},"処理":["空白を含む文の字数が空白を除いた数になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("漢 字\n と。")
        self.assertEqual(got["max_chars"], 3)
        self.assertEqual(got["sentences"], 1)

    def test_average_rounded_to_one_decimal(self):
        # {"責務":{"test_average_rounded_to_one_decimal":"平均の字数が小数第一位に丸められることを確かめる"},"処理":["1, 1, 2 字の三文で平均 1.333 が 1.3 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("あ。い。うえ。")
        self.assertEqual(got["sentences"], 3)
        self.assertEqual(got["avg_chars"], 1.3)
        self.assertIsInstance(got["avg_chars"], float)

    def test_ratio_rounded_to_two_decimals(self):
        # {"責務":{"test_ratio_rounded_to_two_decimals":"割合が小数第二位に丸められることを確かめる"},"処理":["漢字 1 字と全字数 3 字で 0.33 になることを確かめる","漢字 2 字と全字数 4 字で 0.5 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("日a。")
        self.assertEqual(got["kanji_ratio"], 0.33)
        got = readability.readability_stats("日日ab")
        self.assertEqual(got["kanji_ratio"], 0.5)

    def test_empty_text_gives_all_zero(self):
        # {"責務":{"test_empty_text_gives_all_zero":"空の文章で全部 0 になることを確かめる"},"処理":["空文字列の結果が全部 0 であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats("")
        self.assertEqual(got, {
            "sentences": 0,
            "avg_chars": 0.0,
            "max_chars": 0,
            "kanji_ratio": 0.0,
            "katakana_ratio": 0.0,
        })

    def test_whitespace_only_text_gives_all_zero(self):
        # {"責務":{"test_whitespace_only_text_gives_all_zero":"空白だけの文章で全部 0 になることを確かめる"},"処理":["空白と改行だけの文章の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        got = readability.readability_stats(" \n\t ")
        self.assertEqual(got["sentences"], 0)
        self.assertEqual(got["avg_chars"], 0.0)
        self.assertEqual(got["max_chars"], 0)
        self.assertEqual(got["kanji_ratio"], 0.0)
        self.assertEqual(got["katakana_ratio"], 0.0)

    def test_rejects_non_string(self):
        # {"責務":{"test_rejects_non_string":"文字列以外を ValueError で拒否することを確かめる"},"処理":["None・バイト列・数を渡して ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (None, b"text", 12):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    readability.readability_stats(bad)


    def test_only_sentence_mark_has_no_sentence(self):
        # 句点だけの文章は、空の文として数えず 0 文・全部 0 になることを確かめる
        got = readability.readability_stats("。")
        self.assertEqual(got["sentences"], 0)
        self.assertEqual(got["avg_chars"], 0.0)
        self.assertEqual(got["max_chars"], 0)

    def test_ascii_letters_only(self):
        # 英字だけの文は字数として数え、漢字とカタカナの割合は 0 になることを確かめる
        got = readability.readability_stats("abc.")
        self.assertEqual(got["sentences"], 1)
        self.assertEqual(got["avg_chars"], 3.0)
        self.assertEqual(got["max_chars"], 3)
        self.assertEqual(got["kanji_ratio"], 0.0)
        self.assertEqual(got["katakana_ratio"], 0.0)

    def test_mixed_fullwidth_and_halfwidth_marks_in_one_text(self):
        # 全角の句点と半角のピリオドが混ざっても、同じ区切りとして三文に分かれることを確かめる
        got = readability.readability_stats("ab．cd.ef")
        self.assertEqual(got["sentences"], 3)
        self.assertEqual(got["avg_chars"], 2.0)
        self.assertEqual(got["max_chars"], 2)


if __name__ == "__main__":
    unittest.main()
