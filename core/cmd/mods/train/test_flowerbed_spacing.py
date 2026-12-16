# flowerbed_spacing（U4523）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"株の間隔の計算、丸め、不正な入力の拒否を試験する"}}
import unittest

from flowerbed_spacing import plant_spacing_cm


class PlantSpacingTest(unittest.TestCase):
    # {"責務":{"PlantSpacingTest":"plant_spacing_cm の計算結果と拒否する入力を試験する"}}

    # 試験名: 株の数から一つ引いた数で割る
    def test_divides_by_count_minus_one(self):
        # 300 cm に 4 株なら、間隔は 300 / 3 = 100.0 cm
        self.assertEqual(plant_spacing_cm(300, 4), 100.0)

    # 小数第一位に四捨五入する
    def test_rounds_to_one_decimal(self):
        # 100 / 3 = 33.33… は 33.3 cm
        self.assertEqual(plant_spacing_cm(100, 4), 33.3)

    # 株の数が 2 未満なら拒否する
    def test_count_below_two_is_rejected(self):
        with self.assertRaises(ValueError):
            plant_spacing_cm(100, 1)

    # 長さが 0 以下や数値でない時は拒否する
    def test_invalid_length_is_rejected(self):
        with self.assertRaises(ValueError):
            plant_spacing_cm(0, 3)
        with self.assertRaises(ValueError):
            plant_spacing_cm("100", 3)


if __name__ == "__main__":
    unittest.main()
