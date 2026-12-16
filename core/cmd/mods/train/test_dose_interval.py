# dose_interval（U4711）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"服薬の時刻表の計算と拒否する入力を試験する"}}
import unittest

from dose_interval import dose_times


class DoseTimesTest(unittest.TestCase):
    # {"責務":{"DoseTimesTest":"dose_times の計算結果と拒否する入力を試験する"}}

    # 一日の回数で起床から就寝までを割り、両端を含めて飲む時刻を並べて返す
    def test_spreads_doses_between_wake_and_sleep(self):
        self.assertEqual(dose_times(3, "07:00", "23:00"), ["07:00", "15:00", "23:00"])

    # 回数が 2 の時は起床と就寝の時刻だけになる
    def test_two_doses_are_wake_and_sleep(self):
        self.assertEqual(dose_times(2, "07:00", "23:00"), ["07:00", "23:00"])

    # 回数が 1 の時は起床の時刻に一回だけ飲む
    def test_one_dose_is_at_wake(self):
        self.assertEqual(dose_times(1, "07:00", "23:00"), ["07:00"])

    # 就寝が日をまたぐ時（起床より前）でも正しく間隔を求める
    def test_wraps_past_midnight(self):
        self.assertEqual(dose_times(2, "22:00", "06:00"), ["22:00", "06:00"])

    # 割り切れない間隔は分の小数を切り捨てて、整数の分で並べる
    def test_floor_for_uneven_interval(self):
        # 起床 07:00 から 就寝 07:10 まで（10 分）を 3 回に割ると 0 分・5 分・10 分
        self.assertEqual(dose_times(3, "07:00", "07:10"), ["07:00", "07:05", "07:10"])

    # 回数が 0 や 25 以上、または整数でない時は拒否する
    def test_rejects_bad_dose_count(self):
        for bad in (0, 25, 2.0, True, "3"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    dose_times(bad, "07:00", "23:00")

    # 時刻の形式が不正、または範囲外の時は拒否する
    def test_rejects_bad_time_format(self):
        with self.assertRaises(ValueError):
            dose_times(2, "7:00", "23:00")
        with self.assertRaises(ValueError):
            dose_times(2, "07:00", "24:00")

    # 起床と就寝が同じ時刻の時は間隔を決められないので拒否する
    def test_rejects_same_wake_and_sleep(self):
        with self.assertRaises(ValueError):
            dose_times(2, "07:00", "07:00")


if __name__ == "__main__":
    unittest.main()
