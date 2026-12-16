#!/usr/bin/env python3
# 来客の分量の試験: 基本の量、予備の切り上げ、不正な入力の拒否。
# {"責務":{"ServeCountTest":"servings_needed が基本の量と切り上げた予備を正しく求め、不正な入力を拒否することを確かめる"},
#  "処理":["人数と一人分の掛け算を確かめる","予備の割合が切り上げて足されることを確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from serve_count import servings_needed  # noqa: E402


class ServeCountTest(unittest.TestCase):
    # {"責務":{"ServeCountTest":"来客の分量の試験"},"処理":["基本の量・予備・不正な入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_予備の割合は切り上げて足す(self):
        # {"責務":{"test_予備の割合は切り上げて足す":"予備の切り上げを確かめる"},"処理":["基本の量十五に十%の予備を求める","割り切れない予備が切り上がることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        # 基本 3 × 5 = 15、予備 15 × 10% = 1.5 → 2
        self.assertEqual(servings_needed(3, 5, 10),
                         {"基本": 15, "予備": 2, "合計": 17})

    def test_予備が割り切れる時はそのまま足す(self):
        # {"責務":{"test_予備が割り切れる時はそのまま足す":"割り切れる予備を確かめる"},"処理":["基本の量二十に二十五%の予備を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(servings_needed(4, 5, 25),
                         {"基本": 20, "予備": 5, "合計": 25})

    def test_予備が〇の時は基本の量のまま(self):
        # {"責務":{"test_予備が〇の時は基本の量のまま":"予備〇の境界を確かめる"},"処理":["予備の割合〇を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(servings_needed(2, 7, 0),
                         {"基本": 14, "予備": 0, "合計": 14})

    def test_不正な入力はValueErrorになる(self):
        # {"責務":{"test_不正な入力はValueErrorになる":"人数・量・割合の範囲外と型違いを拒否することを確かめる"},"処理":["不正な値を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [(0, 5, 10), (3, 0, 10), (3, 5, -1), (3, 5, 1.5), (True, 5, 10)]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    servings_needed(*args)


if __name__ == "__main__":
    unittest.main()
