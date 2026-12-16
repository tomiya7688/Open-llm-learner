# concrete_volume（U4525）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"コンクリートの量の計算、丸め、不正な入力の拒否を試験する"}}
import unittest

from concrete_volume import concrete_m3


class ConcreteM3Test(unittest.TestCase):
    # {"責務":{"ConcreteM3Test":"concrete_m3 の計算結果と拒否する入力を試験する"}}

    # 試験名: 縦と横と厚さを掛けて立方メートルで返す
    def test_multiplies_and_returns_cubic_meters(self):
        # 4 m × 2.5 m × 10 cm は 4 × 2.5 × 0.1 = 1.0 m³
        self.assertEqual(concrete_m3(4, 2.5, 10), 1.0)

    # 小数第二位に四捨五入する
    def test_rounds_to_two_decimals(self):
        # 3 × 3 × 0.05 = 0.45 m³ （丸め前の誤差を避けて確かめる）
        self.assertEqual(concrete_m3(3, 3, 5), 0.45)
        # 1 × 1 × 0.125 = 0.125 は小数第二位で 0.13
        self.assertEqual(concrete_m3(1, 1, 12.5), 0.13)

    # 0 以下の寸法は拒否する
    def test_non_positive_dimension_is_rejected(self):
        with self.assertRaises(ValueError):
            concrete_m3(0, 2, 10)
        with self.assertRaises(ValueError):
            concrete_m3(2, 2, -5)

    # 数値でない値は拒否する
    def test_non_number_is_rejected(self):
        with self.assertRaises(ValueError):
            concrete_m3("4", 2, 10)


if __name__ == "__main__":
    unittest.main()
