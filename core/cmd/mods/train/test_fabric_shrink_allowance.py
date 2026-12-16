#!/usr/bin/env python3
# 布の縮み率の試験: 縮み率と洗う回数の掛け算・小数点以下一桁の四捨五入・単位と表示・不正な入力の拒否を確かめる。
# {"責務":{"TestFabricShrinkAllowance":"fabric_shrink_allowance が布の種類と洗う回数から増し分（センチメートル）を返し、不正な入力を拒否することを確かめる"},"処理":["代表的な値で増し分を確かめる","四捨五入の向きを確かめる","単位と表示の形を確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabric_shrink_allowance  # noqa: E402


class TestFabricShrinkAllowance(unittest.TestCase):
    # {"責務":{"TestFabricShrinkAllowance":"布の縮み率の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_allowance_is_rate_times_length_times_washes(self):
        # 綿 100 cm を 2 回洗う: 100 * 0.03 * 2 = 6.0 cm
        result = fabric_shrink_allowance.fabric_shrink_allowance("cotton", 100, 2)
        self.assertEqual(result["allowance_cm"], 6.0)
        # 洗わない時は増し分が 0 になる
        result = fabric_shrink_allowance.fabric_shrink_allowance("wool", 80, 0)
        self.assertEqual(result["allowance_cm"], 0.0)

    def test_rounds_half_up_to_one_decimal(self):
        # 麻 50 cm を 3 回洗う: 50 * 0.025 * 3 = 3.75 は、小数点以下一桁で四捨五入して 3.8
        result = fabric_shrink_allowance.fabric_shrink_allowance("linen", 50, 3)
        self.assertEqual(result["allowance_cm"], 3.8)

    def test_unit_and_display_form(self):
        # 増し分は小数点以下一桁の数値で、表示は決まった形になる
        result = fabric_shrink_allowance.fabric_shrink_allowance("polyester", 200, 1)
        self.assertIsInstance(result["allowance_cm"], float)
        self.assertEqual(result["allowance_cm"], 2.0)
        self.assertEqual(result["display"], "増し分 2.0 センチメートル（polyester・1 回洗う）")

    def test_invalid_input_raises_value_error(self):
        # 未知の布、範囲外の寸法や洗う回数、真偽値や文字列は拒否する
        cases = [
            ("silk", 100, 1),
            ("cotton", 0, 1),
            ("cotton", 1001, 1),
            ("cotton", 100, -1),
            ("cotton", 100, 51),
            ("cotton", 100, 1.0),
            ("cotton", True, 1),
            ("cotton", "100", 1),
        ]
        for fabric, length, washes in cases:
            with self.subTest(fabric=fabric, length=length, washes=washes):
                with self.assertRaises(ValueError):
                    fabric_shrink_allowance.fabric_shrink_allowance(fabric, length, washes)


if __name__ == "__main__":
    unittest.main()
