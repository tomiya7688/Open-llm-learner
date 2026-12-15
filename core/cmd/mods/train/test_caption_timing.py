#!/usr/bin/env python3
# 字幕の時間割り（U3312）の試験: 空の列、文字数の比の割り当て、end と総時間の一致、一行の折り、入力の拒否を確かめる。
# {"責務":{"CaptionTimingTest":"plan_captions が仕様どおりの字幕の行と時間を返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["空の列で [] を返すことを確かめる","文字数の比で時間を割り当てることを確かめる","最後の end が総時間と一致することを確かめる","一行の最大文字数で折ることを確かめる","総時間・最大文字数・文の列の不正を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import math
import sys
import unittest
from pathlib import Path

# 同じフォルダの caption_timing を読めるように、このファイルの場所を検索パスに足す。
sys.path.insert(0, str(Path(__file__).resolve().parent))

from caption_timing import plan_captions  # noqa: E402


class CaptionTimingTest(unittest.TestCase):
    # {"責務":"plan_captions の正常系と拒否を試験する","処理":["空・比・end・折り・拒否の順に確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_empty_sentences_returns_empty_list(self):
        # 文が一つもなければ、字幕の行も作らない。
        self.assertEqual(plan_captions([], 5, 10), [])

    def test_time_is_split_by_character_ratio(self):
        # 文字数が 2 と 4 なので、総時間 6 秒は 2 秒と 4 秒に割り当てられる。
        result = plan_captions(["ab", "cdef"], 6, 10)
        self.assertEqual(
            result,
            [
                {"start": 0.0, "end": 2.0, "text": "ab"},
                {"start": 2.0, "end": 6.0, "text": "cdef"},
            ],
        )

    def test_each_start_equals_previous_end(self):
        # 前の行の end が次の行の start と一致し、時間が途切れない。
        result = plan_captions(["ab", "cdef", "ghi"], 9, 10)
        self.assertEqual(result[0]["start"], 0.0)
        for previous, current in zip(result, result[1:]):
            self.assertEqual(previous["end"], current["start"])

    def test_last_end_equals_total_seconds(self):
        # 最後の end は総時間と一致する（小数の総時間でも同じ）。
        result = plan_captions(["hello", "world!!"], 12.5, 100)
        self.assertEqual(result[-1]["end"], 12.5)

    def test_end_is_rounded_to_three_decimals(self):
        # 三つの等しい行は 1/3 ずつになり、小数第三位に丸められる。
        result = plan_captions(["a", "b", "c"], 1, 10)
        self.assertEqual([row["end"] for row in result], [0.333, 0.667, 1.0])
        for row in result:
            self.assertEqual(row["end"], round(row["end"], 3))

    def test_long_sentence_is_folded_by_characters(self):
        # 七文字を最大三文字で折ると、三・三・一文字の行になる。
        result = plan_captions(["abcdefg"], 7, 3)
        self.assertEqual([row["text"] for row in result], ["abc", "def", "g"])
        self.assertEqual([row["end"] for row in result], [3.0, 6.0, 7.0])

    def test_each_line_fits_max_chars(self):
        # どの行も最大文字数を超えず、空の行はできない。
        result = plan_captions(["これは少し長い訳文です。", "短い"], 10, 4)
        for row in result:
            self.assertLessEqual(len(row["text"]), 4)
            self.assertNotEqual(row["text"], "")

    def test_surrounding_whitespace_is_trimmed(self):
        # 文の前後の空白は除かれ、文字数の数え方に入らない。
        result = plan_captions(["  hi  "], 2, 10)
        self.assertEqual(result, [{"start": 0.0, "end": 2.0, "text": "hi"}])

    def test_folding_trims_pieces_and_drops_blank_lines(self):
        # 「ab cd」を三文字で折ると「ab 」と「cd」になり、前後の空白を除いた「ab」「cd」になる。
        result = plan_captions(["ab cd"], 4, 3)
        self.assertEqual([row["text"] for row in result], ["ab", "cd"])

    def test_rejects_non_positive_or_non_finite_total_seconds(self):
        # 0・負・NaN・無限大は時間として不正なので拒否する。
        for bad in [0, -1, -0.5, math.nan, math.inf, -math.inf]:
            with self.subTest(total_seconds=bad):
                with self.assertRaises(ValueError):
                    plan_captions(["a"], bad, 10)

    def test_rejects_bool_and_non_number_total_seconds(self):
        # bool は数に見えても拒否し、文字列も拒否する。
        for bad in [True, False, "5", None]:
            with self.subTest(total_seconds=bad):
                with self.assertRaises(ValueError):
                    plan_captions(["a"], bad, 10)

    def test_rejects_too_large_int_total_seconds(self):
        # float に変換できない非常に大きい int は、有限の数として拒否する。
        with self.assertRaises(ValueError):
            plan_captions(["a"], 10 ** 400, 10)

    def test_rejects_invalid_max_chars(self):
        # 0・負・bool・小数は文字数として不正なので拒否する。
        for bad in [0, -3, True, 1.5, "10", None]:
            with self.subTest(max_chars=bad):
                with self.assertRaises(ValueError):
                    plan_captions(["a"], 5, bad)

    def test_rejects_str_as_sentences(self):
        # 文字列を一つの文として渡しても、文の列ではないので拒否する。
        with self.assertRaises(ValueError):
            plan_captions("abc", 5, 10)

    def test_rejects_blank_or_non_str_sentence_items(self):
        # 空文字・空白だけ・str 以外の要素は拒否する。
        for bad in [[""], ["  "], ["ok", ""], [1], ["ok", None]]:
            with self.subTest(sentences=bad):
                with self.assertRaises(ValueError):
                    plan_captions(bad, 5, 10)


if __name__ == "__main__":
    unittest.main()
