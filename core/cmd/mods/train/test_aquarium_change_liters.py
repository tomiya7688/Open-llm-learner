# aquarium_change_liters（U5416）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"水槽の水の入れ替え量の計算、丸め、拒否する入力、結果の型と表示を試験する"}}
import unittest

from aquarium_change_liters import aquarium_change_liters


class AquariumChangeLitersTest(unittest.TestCase):
    # {"責務":{"AquariumChangeLitersTest":"aquarium_change_liters の計算結果・丸め・拒否する入力・表示を試験する"}}

    # 試験名: 代表的な値で寸法と割合から水の量を求める
    def test_representative_values(self):
        # 30 × 30 × 30 の 100% は 27000 立方センチメートル、つまり 27.0 リットル
        self.assertEqual(aquarium_change_liters(30, 30, 30, 100), 27.0)
        # 45 × 30 × 20 の 33% は 8910 立方センチメートル、つまり 8.91 リットルで、小数第一位は 8.9
        self.assertEqual(aquarium_change_liters(45, 30, 20, 33), 8.9)

    # 試験名: 小数第一位の半分は切り上げる（四捨五入）
    def test_rounds_half_up_to_one_decimal(self):
        # 10 × 10 × 10 の 25% は 0.25 リットルで、四捨五入すると 0.3
        self.assertEqual(aquarium_change_liters(10, 10, 10, 25), 0.3)

    # 試験名: 最小の入力は 0.0 を返す
    def test_minimum_input_returns_zero(self):
        self.assertEqual(aquarium_change_liters(1, 1, 1, 1), 0.0)

    # 試験名: 寸法や割合が範囲外、または負の値なら ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            aquarium_change_liters(0, 30, 30, 50)
        with self.assertRaises(ValueError):
            aquarium_change_liters(301, 30, 30, 50)
        with self.assertRaises(ValueError):
            aquarium_change_liters(30, 30, 30, 0)
        with self.assertRaises(ValueError):
            aquarium_change_liters(30, 30, 30, 101)
        with self.assertRaises(ValueError):
            aquarium_change_liters(-5, 30, 30, 50)

    # 試験名: 数値でない・bool・NaN は ValueError
    def test_rejects_non_numeric_and_nan(self):
        with self.assertRaises(ValueError):
            aquarium_change_liters(True, 30, 30, 50)
        with self.assertRaises(ValueError):
            aquarium_change_liters("30", 30, 30, 50)
        with self.assertRaises(ValueError):
            aquarium_change_liters(30, 30, 30, float("nan"))

    # 試験名: 結果は浮動小数点数で、小数第一位の一桁表示になる
    def test_result_type_and_display(self):
        result = aquarium_change_liters(45, 30, 20, 33)
        self.assertIsInstance(result, float)
        # 単位はリットル。表示は小数第一位の一桁
        self.assertEqual(f"{result:.1f} リットル", "8.9 リットル")


if __name__ == "__main__":
    unittest.main()
