# flower_water_change_days（U5415）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"区分の判定、範囲外の拒否、表示文を試験する"}}
import unittest

from flower_water_change_days import flower_water_change_days, flower_water_change_days_display


class FlowerWaterChangeDaysTest(unittest.TestCase):
    # {"責務":{"FlowerWaterChangeDaysTest":"水替えの間隔の区分と拒否する入力、表示文を試験する"}}

    # 試験名: 代表的な室温で区分どおりの日数になる
    def test_representative_temperatures(self):
        self.assertEqual(flower_water_change_days(30.0), 1)
        self.assertEqual(flower_water_change_days(20.0), 2)
        self.assertEqual(flower_water_change_days(5.0), 3)

    # 試験名: 区分の境目の温度は上の区分に入る
    def test_boundaries_belong_to_upper_band(self):
        self.assertEqual(flower_water_change_days(25), 1)
        self.assertEqual(flower_water_change_days(24.9), 2)
        self.assertEqual(flower_water_change_days(15), 2)
        self.assertEqual(flower_water_change_days(14.9), 3)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_and_bad_values(self):
        with self.assertRaises(ValueError):
            flower_water_change_days(-10.1)
        with self.assertRaises(ValueError):
            flower_water_change_days(45.1)
        with self.assertRaises(ValueError):
            flower_water_change_days(float("nan"))
        with self.assertRaises(ValueError):
            flower_water_change_days(True)

    # 試験名: 結果は整数の日数で、表示文は単位「日」を付ける
    def test_result_is_int_days_and_display(self):
        days = flower_water_change_days(20.0)
        self.assertIsInstance(days, int)
        self.assertEqual(flower_water_change_days_display(days), "2 日")
        self.assertEqual(flower_water_change_days_display(0), "0 日")

    # 試験名: 表示文は負の値や整数でない値を拒否する
    def test_display_rejects_bad_days(self):
        with self.assertRaises(ValueError):
            flower_water_change_days_display(-1)
        with self.assertRaises(ValueError):
            flower_water_change_days_display(1.5)


if __name__ == "__main__":
    unittest.main()
