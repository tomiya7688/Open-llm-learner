# sleep_hours_mean（U5504）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"睡眠時間の平均を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from sleep_hours_mean import sleep_hours_mean


class SleepHoursMeanTest(unittest.TestCase):
    # {"責務":{"SleepHoursMeanTest":"sleep_hours_mean の計算結果と拒否する入力を試験する"}}

    # 試験名: 各夜の分（起床 − 就寝、0 時を跨ぐ時は 1440 分を足す）を代表的な値で確かめる
    def test_each_night_minutes(self):
        # 23:00 から 07:00 は 8 時間（0 時を跨ぐ）
        self.assertEqual(sleep_hours_mean([("23:00", "07:00")]), 8.0)
        # 01:00 から 09:00 は 8 時間（0 時を跨がない）
        self.assertEqual(sleep_hours_mean([("01:00", "09:00")]), 8.0)
        # 22:30 から 06:00 は 7.5 時間。平均もそのまま 7.5
        self.assertEqual(sleep_hours_mean([("22:30", "06:00")]), 7.5)

    # 試験名: 平均を小数第一位に half-up で四捨五入する
    def test_mean_round_half_up(self):
        # 22:30〜06:00（450 分）と 23:30〜07:30（480 分）の平均は 465 分 = 7.75 時間。half-up で 7.8
        self.assertEqual(sleep_hours_mean([("22:30", "06:00"), ("23:30", "07:30")]), 7.8)

    # 試験名: 負の値や範囲外の入力は ValueError（件数・時刻の範囲）
    def test_rejects_out_of_range(self):
        # 件数が 0 件、32 件
        with self.assertRaises(ValueError):
            sleep_hours_mean([])
        with self.assertRaises(ValueError):
            sleep_hours_mean([("23:00", "07:00")] * 32)
        # 時刻が範囲外（24:00、12:60）
        with self.assertRaises(ValueError):
            sleep_hours_mean([("24:00", "07:00")])
        with self.assertRaises(ValueError):
            sleep_hours_mean([("23:00", "12:60")])

    # 試験名: 時刻の形が違う・文字列でない入力は ValueError
    def test_rejects_bad_form(self):
        # 1 桁の時、区切りのない形
        with self.assertRaises(ValueError):
            sleep_hours_mean([("7:00", "09:00")])
        with self.assertRaises(ValueError):
            sleep_hours_mean([("0700", "09:00")])
        # 時刻が文字列でない
        with self.assertRaises(ValueError):
            sleep_hours_mean([(2300, "07:00")])
        # 組の形が違う
        with self.assertRaises(ValueError):
            sleep_hours_mean([("23:00",)])

    # 試験名: 結果は小数第一位までの float で、単位は時間
    def test_result_type_and_display(self):
        result = sleep_hours_mean([("22:30", "06:00"), ("23:30", "07:30")])
        self.assertIsInstance(result, float)
        self.assertEqual(repr(result), "7.8")
        self.assertEqual(round(result, 1), result)


if __name__ == "__main__":
    unittest.main()
