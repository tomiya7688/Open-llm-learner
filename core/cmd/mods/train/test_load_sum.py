#!/usr/bin/env python3
# 荷物の重さの合計と積載（load_sum）の試験。
# {"責務":{"LoadSumTest":"load_plan が合計と、上限を超えない範囲で先頭から積む量を正しく返すことを確かめる"},
#  "処理":["上限内で先頭から積むことを確かめる","不正な入力を例外にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import load_sum  # noqa: E402


class LoadSumTest(unittest.TestCase):
    # {"責務":{"LoadSumTest":"荷物の重さの合計と積載の試験"},"処理":["合計と積載の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_上限を超えない範囲で先頭から積む(self):
        # {"責務":{"test_上限を超えない範囲で先頭から積む":"上限を超える荷物で止まり、後ろの軽い荷物は積まないことを確かめる"},"処理":["上限内に収まる一覧を与える","途中で上限を超える一覧を与える"],"引数":[],"戻り値":[],"副作用":{}}
        result = load_sum.load_plan([3, 4, 5, 1], 10)
        # 3 + 4 = 7 まで積み、次の 5 で 12 になるので止まる（後ろの 1 は積まない）
        self.assertEqual(result, {"合計": 13, "積んだ数": 2, "積んだ合計": 7})
        # 上限ちょうどまで積める
        exact = load_sum.load_plan([5, 5], 10)
        self.assertEqual(exact, {"合計": 10, "積んだ数": 2, "積んだ合計": 10})
        # 空の一覧は合計 0、積んだ数 0
        empty = load_sum.load_plan([], 10)
        self.assertEqual(empty, {"合計": 0, "積んだ数": 0, "積んだ合計": 0})

    def test_不正な入力は例外にする(self):
        # {"責務":{"test_不正な入力は例外にする":"負の重さ・負の上限・数でない入力が ValueError になることを確かめる"},"処理":["不正な入力を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            load_sum.load_plan([3, -1], 10)
        with self.assertRaises(ValueError):
            load_sum.load_plan([3, 4], -1)
        with self.assertRaises(ValueError):
            load_sum.load_plan([3, "4"], 10)
        with self.assertRaises(ValueError):
            load_sum.load_plan(3, 10)


if __name__ == "__main__":
    unittest.main()
