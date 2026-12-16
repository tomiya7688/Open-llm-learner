#!/usr/bin/env python3
# 点数の平均と分布（score_stats）の試験。
# {"責務":{"ScoreStatsTest":"score_summary が平均・最高・最低・人数を正しく返し、不正な入力を例外にすることを確かめる"},
#  "処理":["空の一覧が例外になることを確かめる","平均の小数第一位と分布を確かめる","整数でない値が例外になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_stats  # noqa: E402


class ScoreStatsTest(unittest.TestCase):
    # {"責務":{"ScoreStatsTest":"点数の平均と分布の試験"},"処理":["平均・最高・最低・人数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_空の一覧は例外にし_平均と分布を返す(self):
        # {"責務":{"test_空の一覧は例外にし_平均と分布を返す":"空の一覧は例外、通常の一覧は平均と分布を返すことを確かめる"},"処理":["空の一覧を与える","通常の一覧を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            score_stats.score_summary([])
        result = score_stats.score_summary([70, 80, 80, 91])
        # 平均は 321 ÷ 4 = 80.25 を小数第一位で四捨五入して 80.3
        self.assertEqual(result["平均"], Decimal("80.3"))
        self.assertEqual(result["最高"], 91)
        self.assertEqual(result["最低"], 70)
        self.assertEqual(result["人数"], {70: 1, 80: 2, 91: 1})

    def test_整数でない値は例外にする(self):
        # {"責務":{"test_整数でない値は例外にする":"小数・文字列・真偽値・一覧でない入力が ValueError になることを確かめる"},"処理":["不正な入力を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            score_stats.score_summary([70, 80.5])
        with self.assertRaises(ValueError):
            score_stats.score_summary([70, "80"])
        with self.assertRaises(ValueError):
            score_stats.score_summary([True, 80])
        with self.assertRaises(ValueError):
            score_stats.score_summary(70)


if __name__ == "__main__":
    unittest.main()
