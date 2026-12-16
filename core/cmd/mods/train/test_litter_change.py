# litter_change（U4705）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"猫砂の量・頭数・使用量から交換の目安の日数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from litter_change import litter_change_days


class LitterChangeDaysTest(unittest.TestCase):
    # {"責務":{"LitterChangeDaysTest":"litter_change_days の計算結果と拒否する入力を試験する"}}

    # 砂の量を一日の使用量と頭数で割り、交換の日数を切り上げる
    def test_divides_litter_by_daily_total_and_rounds_up(self):
        # 600 g の砂、2 頭、一頭 50 g/日 なら 600 / 100 = 6 日
        self.assertEqual(litter_change_days(600, 2, 50), 6)
        # 500 g の砂、2 頭、一頭 50 g/日 なら 5 日ちょうど
        self.assertEqual(litter_change_days(500, 2, 50), 5)
        # 550 g の砂、2 頭、一頭 50 g/日 なら 5.5 日を切り上げて 6 日
        self.assertEqual(litter_change_days(550, 2, 50), 6)

    # 砂が少なくても、結果は 1 日以上になる
    def test_returns_at_least_one_day(self):
        self.assertEqual(litter_change_days(1, 1, 50), 1)

    # 頭数が 1 未満、整数でない、bool の時は ValueError にする
    def test_rejects_invalid_cat_count(self):
        with self.assertRaises(ValueError):
            litter_change_days(600, 0, 50)
        with self.assertRaises(ValueError):
            litter_change_days(600, 1.5, 50)
        with self.assertRaises(ValueError):
            litter_change_days(600, True, 50)

    # 砂の量または使用量が 0 以下、数値でない時は ValueError にする
    def test_rejects_invalid_litter_or_usage(self):
        with self.assertRaises(ValueError):
            litter_change_days(0, 2, 50)
        with self.assertRaises(ValueError):
            litter_change_days(600, 2, -1)
        with self.assertRaises(ValueError):
            litter_change_days("600", 2, 50)


if __name__ == "__main__":
    unittest.main()
