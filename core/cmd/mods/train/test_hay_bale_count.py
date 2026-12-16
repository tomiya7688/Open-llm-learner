#!/usr/bin/env python3
# 干し草の梱数の試験: 必要量の計算・切り上げ・単位と表示・不正な入力の拒否を確かめる。
# {"責務":{"TestHayBaleCount":"hay_bale_count が頭数・日数・一頭一日の量・一梱の重さから梱数を切り上げで返し、不正な入力を拒否することを確かめる"},"処理":["代表的な値で梱数を確かめる","切り上げの向きを確かめる","単位と表示の形を確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hay_bale_count  # noqa: E402


class TestHayBaleCount(unittest.TestCase):
    # {"責務":{"TestHayBaleCount":"干し草の梱数の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_bales_for_exact_multiple(self):
        # 3 頭 10 日 6.0 kg で 180 kg。20 kg の梱なら 9 梱ちょうど
        self.assertEqual(hay_bale_count.hay_bale_count(3, 10, 6.0, 20)["bales"], 9)
        # 10 頭 30 日 2.0 kg で 600 kg。60 kg の梱なら 10 梱ちょうど
        self.assertEqual(hay_bale_count.hay_bale_count(10, 30, 2.0, 60)["bales"], 10)

    def test_rounds_up_to_whole_bales(self):
        # 3 頭 10 日 5.5 kg で 165 kg。20 kg の梱で 8.25 梱なので切り上げて 9 梱
        self.assertEqual(hay_bale_count.hay_bale_count(3, 10, 5.5, 20)["bales"], 9)
        # 1 頭 1 日 0.1 kg でも、梱が少しでも要るなら 1 梱
        self.assertEqual(hay_bale_count.hay_bale_count(1, 1, 0.1, 1)["bales"], 1)

    def test_unit_and_display_form(self):
        # 梱数は整数で、表示は決まった形になる
        result = hay_bale_count.hay_bale_count(3, 10, 5.5, 20)
        self.assertIsInstance(result["bales"], int)
        self.assertEqual(result["display"], "干し草 9 梱（必要量 165.0 キログラム）")

    def test_invalid_input_raises_value_error(self):
        # 範囲外の頭数・日数・量・梱の重さ、整数でない頭数、真偽値は拒否する
        cases = [
            (0, 10, 5.0, 20),
            (1001, 10, 5.0, 20),
            (3, 0, 5.0, 20),
            (3, 367, 5.0, 20),
            (3.0, 10, 5.0, 20),
            (3, 10, 0.05, 20),
            (3, 10, 50.5, 20),
            (3, 10, 5.0, 0),
            (3, 10, 5.0, 201),
            (True, 10, 5.0, 20),
            (3, 10, "5.0", 20),
        ]
        for head, days, kg, bale in cases:
            with self.subTest(head=head, days=days, kg=kg, bale=bale):
                with self.assertRaises(ValueError):
                    hay_bale_count.hay_bale_count(head, days, kg, bale)


if __name__ == "__main__":
    unittest.main()
