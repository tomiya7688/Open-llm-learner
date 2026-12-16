#!/usr/bin/env python3
# 材料の歩留まりと必要量の試験: 切り上げ、歩留まりの範囲外の例外、小数の扱い。
# {"責務":{"YieldCalcTest":"required_input が歩留まりから必要量を切り上げて返し、範囲外で例外にすることを確かめる"},
#  "処理":["切り上げの結果を確かめる","小数の歩留まりで誤差により余計な一単位が出ないことを確かめる","範囲外と型の誤りで例外になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yield_calc  # noqa: E402


class YieldCalcTest(unittest.TestCase):
    # {"責務":{"YieldCalcTest":"歩留まりから必要な材料の量を求める試験をまとめる"},"処理":["切り上げと例外の試験を実行する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_range_and_round_up(self):
        # {"責務":{"test_range_and_round_up":"歩留まりが範囲外なら例外にし、切り上げて返す"},"処理":["切り上げの結果を確かめる","範囲外の歩留まりで例外になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        # 100 を 0.8 で割ると 125 ちょうど
        self.assertEqual(yield_calc.required_input(100, 0.8), 125)
        # 100 を 0.75 で割ると 133.33… なので 134 に切り上げる
        self.assertEqual(yield_calc.required_input(100, 0.75), 134)
        # 歩留まり 1 は同じ量
        self.assertEqual(yield_calc.required_input(50, 1), 50)
        # 目標 0 は 0
        self.assertEqual(yield_calc.required_input(0, 0.5), 0)
        # 範囲外は例外（0 と 1 より大きい値）
        with self.assertRaises(ValueError):
            yield_calc.required_input(10, 0)
        with self.assertRaises(ValueError):
            yield_calc.required_input(10, 1.01)
        with self.assertRaises(ValueError):
            yield_calc.required_input(10, -0.5)

    def test_decimal_yield_is_exact(self):
        # {"責務":{"test_decimal_yield_is_exact":"小数の歩留まりで誤差により余計な一単位が出ないことを確かめる"},"処理":["7 を 0.7 で割ると 10 になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        # 2 進の誤差で 11 にならず、十進の 0.7 として 10 を返す
        self.assertEqual(yield_calc.required_input(7, 0.7), 10)

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"負の目標・型の誤りで ValueError になる"},"処理":["負の目標と非数の入力を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            yield_calc.required_input(-1, 0.5)
        with self.assertRaises(ValueError):
            yield_calc.required_input("10", 0.5)
        with self.assertRaises(ValueError):
            yield_calc.required_input(10, True)


if __name__ == "__main__":
    unittest.main()
