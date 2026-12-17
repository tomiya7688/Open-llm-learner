# watering_interval_days（U5311）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"水やりの間隔の計算、拒否する入力、表示の形を試験する"}}
import unittest

from watering_interval_days import watering_interval_days, watering_interval_label


class WateringIntervalDaysTest(unittest.TestCase):
    # {"責務":{"WateringIntervalDaysTest":"watering_interval_days の計算結果と拒否する入力を試験する"}}

    # 試験名: 基準の日数に鉢の係数を掛け、四捨五入した値になる
    def test_rounded_base_times_factor(self):
        # 春の素焼きは 3 × 0.8 = 2.4 → 2、春のプラスチックは 3 × 1.2 = 3.6 → 4
        self.assertEqual(watering_interval_days("春", "素焼き"), 2)
        self.assertEqual(watering_interval_days("春", "プラスチック"), 4)
        # 冬の素焼きは 7 × 0.8 = 5.6 → 6、冬のプラスチックは 7 × 1.2 = 8.4 → 8
        self.assertEqual(watering_interval_days("冬", "素焼き"), 6)
        self.assertEqual(watering_interval_days("冬", "プラスチック"), 8)

    # 試験名: 端数は四捨五入する（秋のプラスチックは 4 × 1.2 = 4.8 → 5、夏の素焼きは 2 × 0.8 = 1.6 → 2）
    def test_half_and_near_values_round_up(self):
        self.assertEqual(watering_interval_days("秋", "プラスチック"), 5)
        self.assertEqual(watering_interval_days("夏", "素焼き"), 2)

    # 試験名: 季節と素材の組み合わせは全部で 8 通りあり、どれも 1 日以上になる
    def test_all_combinations_are_at_least_one_day(self):
        results = [
            watering_interval_days(season, pot)
            for season in ["春", "夏", "秋", "冬"]
            for pot in ["素焼き", "プラスチック"]
        ]
        self.assertEqual(results, [2, 4, 2, 2, 3, 5, 6, 8])
        self.assertTrue(all(days >= 1 for days in results))

    # 試験名: 表に無い季節・素材、または型の違う値は ValueError
    def test_rejects_unknown_season_or_pot(self):
        with self.assertRaises(ValueError):
            watering_interval_days("梅雨", "素焼き")
        with self.assertRaises(ValueError):
            watering_interval_days("春", "金属")
        with self.assertRaises(ValueError):
            watering_interval_days(None, "素焼き")

    # 試験名: 表示の形は「N日ごと」で、整数でない・1 未満の値は ValueError
    def test_label_shows_days_and_rejects_bad_values(self):
        days = watering_interval_days("冬", "プラスチック")
        self.assertIsInstance(days, int)
        self.assertEqual(watering_interval_label(days), "8日ごと")
        with self.assertRaises(ValueError):
            watering_interval_label(0)
        with self.assertRaises(ValueError):
            watering_interval_label(2.5)
        with self.assertRaises(ValueError):
            watering_interval_label(True)
