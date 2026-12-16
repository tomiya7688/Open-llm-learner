#!/usr/bin/env python3
# 総当たり戦の勝敗表の試験: 勝ち点の高い順に並ぶこと、同点は名前の順、不正な入力の例外。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import round_robin  # noqa: E402


class RoundRobinTest(unittest.TestCase):
    # {"責務":{"RoundRobinTest":"総当たり戦の勝敗表の試験"},"処理":["勝ち点の計算と並びを確かめる","不正な入力が例外になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_勝ち点の高い順に並べて返す(self):
        # {"責務":{"test_勝ち点の高い順に並べて返す":"勝ち点が降順に並び、同点は名前の順になることを確かめる"},"処理":["3 人の総当たりの結果を与える","勝ち点・勝ち・引き分け・負けを確かめる","同点の並びを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        results = [
            ("甲", "乙", "a"),     # 甲が勝ち
            ("甲", "丙", "draw"),  # 引き分け
            ("乙", "丙", "b"),     # 丙が勝ち
        ]
        table = round_robin.round_robin_table(results, 3, 1)
        # 甲: 勝ち1 引分1 → 4 点、丙: 勝ち1 引分1 → 4 点、乙: 負け2 → 0 点
        self.assertEqual(table, [("丙", 1, 1, 0, 4), ("甲", 1, 1, 0, 4), ("乙", 0, 0, 2, 0)])

    def test_不正な入力は例外にする(self):
        # {"責務":{"test_不正な入力は例外にする":"点数・結果の書式・同じ組み合わせの重複が ValueError になることを確かめる"},"処理":["負の点数を試す","結果の書式が不正な入力を試す","同じ組み合わせの重複を試す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            round_robin.round_robin_table([], -1, 1)
        with self.assertRaises(ValueError):
            round_robin.round_robin_table([("甲", "乙", "win")], 2, 1)
        with self.assertRaises(ValueError):
            round_robin.round_robin_table([("甲", "甲", "draw")], 2, 1)
        with self.assertRaises(ValueError):
            round_robin.round_robin_table([("甲", "乙", "a"), ("乙", "甲", "b")], 2, 1)


if __name__ == "__main__":
    unittest.main()
