# 学習時間の見積もりの試験（U3005）。必要な秒・枠の秒・日数の切り上げと、不正な入力の拒否を確かめる。
# {"責務":{"module":"estimate_train_time の計算と拒否を確かめる"},
#  "処理":["必要な秒・枠の秒・日数・一日で終わるかの計算を確かめる","重なる時間帯が二重に数えられないことを確かめる","不正な数・時刻・時間帯の拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{}}
import unittest

from train_time_estimate import estimate_train_time


class TrainTimeEstimateTest(unittest.TestCase):
    # 見積もりの計算と、拒否される入力を確かめる

    def test_fits_in_one_day(self):
        # 必要な 3600 秒が、一時間の枠に収まる
        result = estimate_train_time(2.0, 1800, [("09:00", "10:00")])
        self.assertEqual(
            result,
            {"required_seconds": 3600.0, "window_seconds": 3600, "days": 1, "fits_in_one_day": True},
        )

    def test_days_are_rounded_up(self):
        # 必要 7200 秒を 1 時間の枠で割ると 2 日、一日で終わらない
        result = estimate_train_time(1, 7200, [("00:00", "01:00")])
        self.assertEqual(result["days"], 2)
        self.assertFalse(result["fits_in_one_day"])
        # 枠が 1 秒余るような場合でも切り上げる
        result = estimate_train_time(1, 3601, [("00:00", "01:00")])
        self.assertEqual(result["days"], 2)

    def test_multiple_windows_are_summed(self):
        # 二つの枠（30 分と 90 分）の合計は 7200 秒
        result = estimate_train_time(1, 7200, [("08:00", "08:30"), ("20:00", "21:30")])
        self.assertEqual(result["window_seconds"], 7200)
        self.assertEqual(result["days"], 1)
        self.assertTrue(result["fits_in_one_day"])

    def test_overlapping_windows_are_not_double_counted(self):
        # 重なる枠は一つにまとめ、枠の秒を二重に数えない
        result = estimate_train_time(1, 10, [("08:00", "10:00"), ("09:00", "11:00")])
        self.assertEqual(result["window_seconds"], 3 * 3600)
        # 接する枠も一つにまとめる
        result = estimate_train_time(1, 10, [("08:00", "09:00"), ("09:00", "10:00")])
        self.assertEqual(result["window_seconds"], 2 * 3600)

    def test_full_day_window_ends_at_24(self):
        # 24:00 を終わりに使える（一日全部の枠は 86400 秒）
        result = estimate_train_time(1, 86400, [("00:00", "24:00")])
        self.assertEqual(result["window_seconds"], 86400)
        self.assertTrue(result["fits_in_one_day"])

    def test_bool_and_non_positive_steps_are_rejected(self):
        # bool は数として扱わず、正でない・有限でない時間は拒否する
        window = [("08:00", "09:00")]
        for bad in (True, False, 0, -1.5, float("inf"), float("nan"), "2"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    estimate_train_time(bad, 10, window)

    def test_total_steps_must_be_positive_integer(self):
        # ステップ数は 1 以上の整数で、bool と小数は拒否する
        window = [("08:00", "09:00")]
        for bad in (True, 0, -3, 1.5, "10", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    estimate_train_time(1, bad, window)

    def test_bad_clock_format_and_range_are_rejected(self):
        # 形が違う時刻、範囲の外の時刻、終了が開始以前の時間帯を拒否する
        for window in (
            [("8:00", "09:00")],
            [("08:00", "9:00")],
            [("25:00", "26:00")],
            [("08:60", "09:00")],
            [("24:30", "24:59")],
            [("09:00", "08:00")],
            [("09:00", "09:00")],
            [(900, "10:00")],
        ):
            with self.subTest(window=window):
                with self.assertRaises(ValueError):
                    estimate_train_time(1, 10, window)

    def test_empty_or_malformed_window_list_is_rejected(self):
        # 時間帯が無い、文字列の列、二つ組でない要素は拒否する
        for windows in ([], "08:00-09:00", [("08:00",)], None, 5):
            with self.subTest(windows=windows):
                with self.assertRaises(ValueError):
                    estimate_train_time(1, 10, windows)


if __name__ == "__main__":
    unittest.main()
