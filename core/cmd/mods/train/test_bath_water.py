# bath_water（U4616）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"湯船のお湯の量の計算と、拒否する入力を試験する"}}
import unittest

from bath_water import bath_water_liters


class BathWaterLitersTest(unittest.TestCase):
    # {"責務":{"BathWaterLitersTest":"bath_water_liters の計算結果と拒否する入力を試験する"}}

    # 試験名: 縦と横と深さの積を千で割り、四捨五入する
    def test_product_divided_by_thousand_and_rounded(self):
        # 200 × 80 × 40 = 640000 立方センチメートルは 640 リットル
        self.assertEqual(bath_water_liters(200, 80, 40), 640)
        # 100 × 100 × 12.355 = 123550 は 123.55 リットルで、四捨五入して 124
        self.assertEqual(bath_water_liters(100, 100, 12.355), 124)
        # 100 × 100 × 12.344 = 123440 は 123.44 リットルで、四捨五入して 123
        self.assertEqual(bath_water_liters(100, 100, 12.344), 123)

    # 戻り値は整数で返す
    def test_returns_int(self):
        self.assertIsInstance(bath_water_liters(100, 100, 10), int)

    # 寸法が 0 以下の時は拒否する（深さ以外の寸法も同じ扱いにする）
    def test_rejects_zero_or_negative_dimension(self):
        with self.assertRaises(ValueError):
            bath_water_liters(100, 100, 0)
        with self.assertRaises(ValueError):
            bath_water_liters(100, 100, -1)
        with self.assertRaises(ValueError):
            bath_water_liters(0, 100, 10)
        with self.assertRaises(ValueError):
            bath_water_liters(100, -5, 10)

    # 数値でない値、真偽値、有限でない値は拒否する
    def test_rejects_non_number(self):
        with self.assertRaises(ValueError):
            bath_water_liters("100", 100, 10)
        with self.assertRaises(ValueError):
            bath_water_liters(True, 100, 10)
        with self.assertRaises(ValueError):
            bath_water_liters(100, float("nan"), 10)
        with self.assertRaises(ValueError):
            bath_water_liters(100, 100, float("inf"))


if __name__ == "__main__":
    unittest.main()
