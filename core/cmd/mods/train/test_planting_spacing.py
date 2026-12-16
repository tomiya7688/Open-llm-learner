# planting_spacing（U4804）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"植え付けの本数と端からの距離、拒否する入力を試験する"}}
import unittest

from planting_spacing import planting_spacing


class PlantingSpacingTest(unittest.TestCase):
    # {"責務":{"PlantingSpacingTest":"planting_spacing の本数・距離と拒否する入力を試験する"}}

    # 試験名: 本数は畝の長さを株間で割った商に 1 を足した数になる
    def test_count_is_floor_quotient_plus_one(self):
        # 100 cm を 30 cm 間隔にすると 100 ÷ 30 = 3 余り 10 なので、本数は 4
        self.assertEqual(planting_spacing(100, 30)["本数"], 4)
        # 100 cm を 25 cm 間隔にすると、ちょうど割り切れて本数は 5
        self.assertEqual(planting_spacing(100, 25)["本数"], 5)

    # 試験名: 余りを両端に分けた距離を返す
    def test_end_distance_is_half_of_remainder(self):
        # 余り 10 cm を両端に分けると、片側は 5 cm
        self.assertEqual(planting_spacing(100, 30)["端からの距離"], 5.0)
        # 割り切れる時は、端からの距離は 0
        self.assertEqual(planting_spacing(100, 25)["端からの距離"], 0.0)

    # 試験名: 畝が株間より短い時は本数 1 を返す
    def test_short_row_gives_one_plant(self):
        # 畝 20 cm は株間 30 cm より短いので、本数は 1 で、距離は畝の半分の 10 cm
        self.assertEqual(planting_spacing(20, 30), {"本数": 1, "端からの距離": 10.0})

    # 試験名: 株間が 0 以下の時は拒否する
    def test_rejects_non_positive_spacing(self):
        # 株間が 0 は割り算ができないので拒否する
        with self.assertRaises(ValueError):
            planting_spacing(100, 0)
        # 株間が負は拒否する
        with self.assertRaises(ValueError):
            planting_spacing(100, -5)

    # 試験名: 負の畝の長さと数値でない入力は拒否する
    def test_rejects_negative_or_non_numeric_length(self):
        # 負の畝の長さは拒否する
        with self.assertRaises(ValueError):
            planting_spacing(-100, 30)
        # 文字列は長さとして扱わない
        with self.assertRaises(ValueError):
            planting_spacing("100", 30)


if __name__ == "__main__":
    unittest.main()
