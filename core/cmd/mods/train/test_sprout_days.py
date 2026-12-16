# sprout_days（U4824）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"温度区分ごとの発芽日数、区分の境、範囲外と未知の種類の拒否を試験する"}}
import unittest

from sprout_days import sprout_days


class SproutDaysTest(unittest.TestCase):
    # {"責務":{"SproutDaysTest":"sprout_days の区分ごとの日数と拒否する入力を試験する"}}

    # 温度の区分ごとに下限と上限の日数を返す
    def test_returns_days_for_each_band(self):
        self.assertEqual(sprout_days("ホウレンソウ", 10), {"下限日数": 10, "上限日数": 20})
        self.assertEqual(sprout_days("ホウレンソウ", 20), {"下限日数": 4, "上限日数": 8})
        self.assertEqual(sprout_days("ホウレンソウ", 30), {"下限日数": 3, "上限日数": 5})

    # 区分の境は下限に含めるので、15 度は次の区分に入る
    def test_boundary_belongs_to_lower_bound_band(self):
        self.assertEqual(sprout_days("レタス", 15), sprout_days("レタス", 15.0))
        self.assertEqual(sprout_days("レタス", 15), {"下限日数": 5, "上限日数": 9})
        self.assertEqual(sprout_days("レタス", 5), {"下限日数": 12, "上限日数": 20})

    # 範囲外の温度（35 度以上、5 度未満、非数）は拒否する
    def test_rejects_temperature_out_of_range(self):
        with self.assertRaises(ValueError):
            sprout_days("ダイコン", 35)
        with self.assertRaises(ValueError):
            sprout_days("ダイコン", 4.9)
        with self.assertRaises(ValueError):
            sprout_days("ダイコン", float("nan"))

    # 表にない種類は拒否する
    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            sprout_days("不明", 20)


if __name__ == "__main__":
    unittest.main()
