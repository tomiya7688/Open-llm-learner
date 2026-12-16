# aquarium_water_change（U4806）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"水換えの量の計算、丸め、拒否する入力を試験する"}}
import unittest

from aquarium_water_change import aquarium_water_change


class AquariumWaterChangeTest(unittest.TestCase):
    # {"責務":{"AquariumWaterChangeTest":"aquarium_water_change の計算結果と拒否する入力を試験する"}}

    # 試験名: 容量に割合を掛け、小数第一位に丸める
    def test_multiplies_and_rounds_to_one_decimal(self):
        # 60 リットルの 30％は 18.0 リットル
        self.assertEqual(aquarium_water_change(60, 30), 18.0)
        # 45 リットルの 33％は 14.85 で、小数第一位に四捨五入すると 14.9
        self.assertEqual(aquarium_water_change(45, 33), 14.9)

    # 試験名: 容量 0 は 0.0 を返す
    def test_zero_capacity_returns_zero(self):
        self.assertEqual(aquarium_water_change(0, 50), 0.0)

    # 試験名: 割合が 0〜100 の外なら拒否する
    def test_rejects_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            aquarium_water_change(60, -1)
        with self.assertRaises(ValueError):
            aquarium_water_change(60, 100.5)

    # 試験名: 割合の境界値 0 と 100 は受け付ける
    def test_accepts_boundary_percent(self):
        self.assertEqual(aquarium_water_change(60, 0), 0.0)
        self.assertEqual(aquarium_water_change(60, 100), 60.0)

    # 試験名: 負の容量や数値でない入力は拒否する
    def test_rejects_bad_capacity_and_types(self):
        with self.assertRaises(ValueError):
            aquarium_water_change(-1, 30)
        with self.assertRaises(ValueError):
            aquarium_water_change("60", 30)
        # bool は数量として扱わない
        with self.assertRaises(ValueError):
            aquarium_water_change(True, 30)
