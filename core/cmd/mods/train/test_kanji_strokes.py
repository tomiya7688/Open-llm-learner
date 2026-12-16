#!/usr/bin/env python3
# 漢字の画数の合計の試験: 表の画数の合計、同じ文字の繰り返し、表にない文字の例外。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kanji_strokes  # noqa: E402


class KanjiStrokesTest(unittest.TestCase):
    # {"責務":{"KanjiStrokesTest":"漢字の画数の合計の試験"},"処理":["画数の合計を確かめる","表にない文字と不正な表が例外になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    TABLE = {"日": 4, "本": 5, "一": 1}

    def test_表にない文字は例外にする(self):
        # {"責務":{"test_表にない文字は例外にする":"表にない文字を含む列が ValueError になることを確かめる"},"処理":["表にない文字を含む列を試す","文字列でない入力と画数が 0 以下の表を試す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            kanji_strokes.total_strokes("日本語", self.TABLE)
        with self.assertRaises(ValueError):
            kanji_strokes.total_strokes(None, self.TABLE)
        with self.assertRaises(ValueError):
            kanji_strokes.total_strokes("一", {"一": 0})

    def test_画数の合計を返す(self):
        # {"責務":{"test_画数の合計を返す":"表の画数を足した合計と、同じ文字の繰り返しを確かめる"},"処理":["日本の合計を確かめる","同じ文字の繰り返しを確かめる","空の列は 0 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(kanji_strokes.total_strokes("日本", self.TABLE), 9)
        self.assertEqual(kanji_strokes.total_strokes("一一一", self.TABLE), 3)
        self.assertEqual(kanji_strokes.total_strokes("", self.TABLE), 0)


if __name__ == "__main__":
    unittest.main()
