# drying_days（U4815）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"厚さと季節係数による乾燥日数の切り上げ、未知の季節と厚さ 0 以下の拒否を試験する"}}
import unittest

from drying_days import drying_days


class DryingDaysTest(unittest.TestCase):
    # {"責務":{"DryingDaysTest":"drying_days の日数計算と拒否する入力を試験する"}}

    # 試験名: 土の厚さに季節の係数を掛けて切り上げ、日数を返す
    def test_thickness_times_coefficient_rounded_up(self):
        # 10 ミリメートル × 春 1.2 = 12 日（浮動小数の誤差で 13 にならないこと）
        self.assertEqual(drying_days(10, "春"), 12)
        # 10 ミリメートル × 夏 0.8 = 8 日
        self.assertEqual(drying_days(10, "夏"), 8)
        # 3 ミリメートル × 冬 2.0 = 6 日
        self.assertEqual(drying_days(3, "冬"), 6)
        # 1 ミリメートル × 夏 0.8 = 0.8 日は切り上げて 1 日
        self.assertEqual(drying_days(1, "夏"), 1)

    # 試験名: 厚さが 0 以下は ValueError
    def test_non_positive_thickness_raises(self):
        with self.assertRaises(ValueError):
            drying_days(0, "春")
        with self.assertRaises(ValueError):
            drying_days(-2, "秋")

    # 試験名: 季節の区分が未知なら ValueError
    def test_unknown_season_raises(self):
        with self.assertRaises(ValueError):
            drying_days(10, "梅雨")
        with self.assertRaises(ValueError):
            drying_days(10, None)


if __name__ == "__main__":
    unittest.main()
