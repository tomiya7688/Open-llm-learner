# snow_load_estimate（U5220）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"雪の重さの見積もり、密度の範囲、拒否する入力、表示の形を試験する"}}
import unittest

from snow_load_estimate import snow_load_estimate, snow_load_estimate_text


class SnowLoadEstimateTest(unittest.TestCase):
    # {"責務":{"SnowLoadEstimateTest":"snow_load_estimate と snow_load_estimate_text の動作を試験する"}}

    # 試験名: 面積と深さと密度から、整数のキログラムを求める
    def test_computes_integer_kilograms(self):
        # 20 平方メートル × 0.5 メートル × 0.4 = 4 トン = 4000 キログラム
        self.assertEqual(snow_load_estimate(20, 50, 0.4), 4000)
        # 10 平方メートル × 0.3 メートル × 0.3 = 0.9 トン = 900 キログラム
        self.assertEqual(snow_load_estimate(10, 30, 0.3), 900)

    # 試験名: 端数は四捨五入で整数キログラムにする
    def test_rounds_half_up_to_integer(self):
        # 1 平方メートル × 0.01 メートル × 0.3 = 3 キログラム（端数なし）
        self.assertEqual(snow_load_estimate(1, 1, 0.3), 3)
        # 1 平方メートル × 0.015 メートル × 0.3 = 4.5 キログラム → 5
        self.assertEqual(snow_load_estimate(1, 1.5, 0.3), 5)

    # 試験名: 深さが 0 の時は 0 キログラムになる
    def test_zero_depth_returns_zero(self):
        self.assertEqual(snow_load_estimate(30, 0, 0.4), 0)

    # 試験名: 密度が設計書の範囲外なら拒否する
    def test_rejects_density_out_of_range(self):
        with self.assertRaises(ValueError):
            snow_load_estimate(20, 50, 0.29)
        with self.assertRaises(ValueError):
            snow_load_estimate(20, 50, 0.51)

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_negative_or_out_of_range(self):
        # 面積は正の数に限る（0 も拒否する）
        with self.assertRaises(ValueError):
            snow_load_estimate(0, 50, 0.4)
        with self.assertRaises(ValueError):
            snow_load_estimate(-20, 50, 0.4)
        with self.assertRaises(ValueError):
            snow_load_estimate(20, -1, 0.4)

    # 試験名: 型が不正な入力は拒否する
    def test_rejects_wrong_type(self):
        with self.assertRaises(ValueError):
            snow_load_estimate("20", 50, 0.4)
        with self.assertRaises(ValueError):
            snow_load_estimate(20, 50, True)
        with self.assertRaises(ValueError):
            snow_load_estimate(20, float("nan"), 0.4)

    # 試験名: 結果の単位（キログラム）と表示の形を確かめる
    def test_text_shows_kilogram_and_estimate(self):
        self.assertEqual(snow_load_estimate_text(4000), "約 4000 キログラム")


if __name__ == "__main__":
    unittest.main()
