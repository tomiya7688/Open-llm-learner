# sleep_average（U4501）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"就寝と起床の時刻から睡眠の時間の平均を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from sleep_average import sleep_average


class SleepAverageTest(unittest.TestCase):
    # {"責務":{"SleepAverageTest":"sleep_average の計算結果と拒否する入力を試験する"}}

    # 試験名: 日をまたぐ就寝と起床の差を分で出す
    def test_day_crossing_difference_in_minutes(self):
        # 23:00 から 07:00 までは 480 分、22:30 から 06:30 までも 480 分
        self.assertEqual(sleep_average([("23:00", "07:00")]), 480)
        self.assertEqual(sleep_average([("22:30", "06:30")]), 480)

    # 同じ日の就寝と起床（日をまたがない組）も差として扱う
    def test_same_day_difference(self):
        self.assertEqual(sleep_average([("01:00", "03:30")]), 150)

    # 複数の組の平均を、組の数で割って出す
    def test_average_over_pairs(self):
        # 480 分と 360 分の平均は 420 分
        result = sleep_average([("23:00", "07:00"), ("01:00", "07:00")])
        self.assertEqual(result, 420)

    # 空の一覧は拒否する
    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            sleep_average([])

    # 時刻の形式や範囲が不正なら拒否する
    def test_rejects_bad_clock(self):
        with self.assertRaises(ValueError):
            sleep_average([("25:00", "07:00")])
        with self.assertRaises(ValueError):
            sleep_average([("23:00", "7:00")])

    # 就寝と起床が同じ時刻の組は判断できないので拒否する
    def test_rejects_same_clock(self):
        with self.assertRaises(ValueError):
            sleep_average([("23:00", "23:00")])
