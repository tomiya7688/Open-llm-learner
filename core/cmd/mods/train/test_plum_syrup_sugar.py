#!/usr/bin/env python3
# 梅シロップの砂糖の量の試験: 割合の掛け算と切り捨て・単位と表示・不正な入力の拒否を確かめる。
# {"責務":{"TestPlumSyrupSugar":"plum_syrup_sugar が梅の重さと割合から砂糖の量（グラム）を返し、不正な入力を拒否することを確かめる"},"処理":["代表的な値で切り捨ての計算を確かめる","単位と表示の形を確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plum_syrup_sugar  # noqa: E402


class TestPlumSyrupSugar(unittest.TestCase):
    # {"責務":{"TestPlumSyrupSugar":"梅シロップの砂糖の量の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_sugar_is_floored_integer_grams(self):
        # 1000 g の七割（7 割）は 700 g、十割は 1000 g
        self.assertEqual(plum_syrup_sugar.plum_syrup_sugar(1000, 7)["sugar_grams"], 700)
        self.assertEqual(plum_syrup_sugar.plum_syrup_sugar(1000, 10)["sugar_grams"], 1000)
        # 1001 g の五割は 500.5 g なので、切り捨てで 500 g
        self.assertEqual(plum_syrup_sugar.plum_syrup_sugar(1001, 5)["sugar_grams"], 500)

    def test_unit_and_display_form(self):
        # 砂糖の量は整数グラムで、表示は決まった形になる
        result = plum_syrup_sugar.plum_syrup_sugar(1000, 8)
        self.assertIsInstance(result["sugar_grams"], int)
        self.assertEqual(result["display"], "砂糖 800 グラム（梅 1000 グラム）")

    def test_invalid_input_raises_value_error(self):
        # 範囲外の割合、0 以下や範囲外の重さ、整数でない値は拒否する
        cases = [
            (1000, 4),
            (1000, 11),
            (0, 7),
            (100001, 7),
            (1000.0, 7),
            (1000, True),
            ("1000", 7),
        ]
        for plum_grams, ratio in cases:
            with self.subTest(plum_grams=plum_grams, ratio=ratio):
                with self.assertRaises(ValueError):
                    plum_syrup_sugar.plum_syrup_sugar(plum_grams, ratio)


if __name__ == "__main__":
    unittest.main()
