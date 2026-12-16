#!/usr/bin/env python3
# 用土の量の試験: 円柱の体積・本数の掛け算・丸め・不正な入力。
# {"責務":{"TestSoilVolume":"soil_liters が円柱の体積をリットルで返し、不正な入力を拒否することを確かめる"},"処理":["一鉢の体積がリットルで求まることを確かめる","本数を掛けて合計になることを確かめる","小数第一位に丸まることを確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soil_volume  # noqa: E402


class TestSoilVolume(unittest.TestCase):
    # {"責務":{"TestSoilVolume":"用土の量の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_円柱の体積を求めリットルで返す(self):
        # 直径 20 cm、深さ 10 cm の鉢は π × 10² × 10 = 3141.6 cm3、約 3.1 L
        self.assertEqual(soil_volume.soil_liters(20, 10, 1), round(math.pi * 10 * 10 * 10 / 1000, 1))
        self.assertEqual(soil_volume.soil_liters(20, 10, 1), 3.1)

    def test_本数を掛けた合計を返す(self):
        # 同じ鉢を 3 本使うと約 9.4 L になる
        self.assertEqual(soil_volume.soil_liters(20, 10, 3), 9.4)

    def test_小数第一位に丸める(self):
        # 直径 10 cm、深さ 10 cm の鉢は 785.4 cm3、約 0.8 L
        self.assertEqual(soil_volume.soil_liters(10, 10, 1), 0.8)

    def test_不正な入力はValueErrorにする(self):
        # 0 以下の寸法、本数 0、整数でない本数、真偽値は拒否する
        cases = [(0, 10, 1), (20, -1, 1), (20, 10, 0), (20, 10, 1.5), (20, 10, True), ("20", 10, 1), (float("inf"), 10, 1)]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    soil_volume.soil_liters(*args)


if __name__ == "__main__":
    unittest.main()
