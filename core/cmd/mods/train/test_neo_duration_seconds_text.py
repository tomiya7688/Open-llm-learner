import unittest

from neo_duration_seconds_text import neo_duration_seconds_text


class NeoDurationSecondsTextTest(unittest.TestCase):
    # 正常系: 秒・分・時間の表示を確認する

    def test_zero_seconds(self):
        self.assertEqual(neo_duration_seconds_text(0), "0 秒")

    def test_seconds_only(self):
        self.assertEqual(neo_duration_seconds_text(45), "45 秒")

    def test_seconds_just_below_minute(self):
        self.assertEqual(neo_duration_seconds_text(59), "59 秒")

    def test_one_minute_thirty_seconds(self):
        self.assertEqual(neo_duration_seconds_text(90), "1 分 30 秒")

    def test_exact_minute(self):
        self.assertEqual(neo_duration_seconds_text(60), "1 分 0 秒")

    def test_two_hours_five_minutes(self):
        self.assertEqual(neo_duration_seconds_text(7500), "2 時間 5 分")

    def test_exact_hour(self):
        self.assertEqual(neo_duration_seconds_text(3600), "1 時間 0 分")

    def test_hours_drop_seconds(self):
        self.assertEqual(neo_duration_seconds_text(3661), "1 時間 1 分")

    def test_minutes_and_seconds_below_hour(self):
        self.assertEqual(neo_duration_seconds_text(3599), "59 分 59 秒")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_duration_seconds_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_duration_seconds_text(-3600)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text(90.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text(True)
        with self.assertRaises(TypeError):
            neo_duration_seconds_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text("90")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text([90])

    def test_rejects_nan_float(self):
        with self.assertRaises(TypeError):
            neo_duration_seconds_text(float("nan"))


if __name__ == "__main__":
    unittest.main()
