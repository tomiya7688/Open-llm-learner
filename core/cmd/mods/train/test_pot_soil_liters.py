# pot_soil_liters（U5305）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"鉢の土の量の式、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from pot_soil_liters import pot_soil_liters


class PotSoilLitersTest(unittest.TestCase):
    # {"責務":{"PotSoilLitersTest":"pot_soil_liters の代表値、拒否する入力、結果の型を試験する"}}

    # 試験名: 円柱の体積に 0.9 を掛けた土の量を代表値で確かめる
    def test_typical_values(self):
        # 直径 20、深さ 10 センチメートルは約 2.827 リットルで、小数第一位を切り上げて 2.9
        self.assertEqual(pot_soil_liters(20, 10), 2.9)
        # 直径 10、深さ 10 センチメートルは約 0.707 リットルで、0.8
        self.assertEqual(pot_soil_liters(10, 10), 0.8)
        # 最小の直径 5、最小の深さ 3 センチメートルは約 0.053 リットルで、0.1
        self.assertEqual(pot_soil_liters(5, 3), 0.1)
        # 最大の直径 100、最大の深さ 100 センチメートルは約 706.858 リットルで、706.9
        self.assertEqual(pot_soil_liters(100, 100), 706.9)

    # 試験名: 直径・深さの範囲外、負の値、数値でない入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            pot_soil_liters(4.9, 10)
        with self.assertRaises(ValueError):
            pot_soil_liters(100.1, 10)
        with self.assertRaises(ValueError):
            pot_soil_liters(10, 2)
        with self.assertRaises(ValueError):
            pot_soil_liters(10, 100.1)
        with self.assertRaises(ValueError):
            pot_soil_liters(-10, 10)
        with self.assertRaises(ValueError):
            pot_soil_liters(True, 10)
        with self.assertRaises(ValueError):
            pot_soil_liters(10, float("inf"))

    # 試験名: 結果は float のリットルで、表示の形は「2.9リットル」になる
    def test_result_is_float_liters(self):
        result = pot_soil_liters(20, 10)
        self.assertIsInstance(result, float)
        self.assertEqual(repr(result), "2.9")
        self.assertEqual(f"{result}リットル", "2.9リットル")


if __name__ == "__main__":
    unittest.main()
