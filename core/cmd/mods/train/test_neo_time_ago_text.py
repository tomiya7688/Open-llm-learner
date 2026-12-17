import unittest

from neo_time_ago_text import time_ago_text


class TimeAgoTextTest(unittest.TestCase):
    # 正常系: 各単位の表示を確認する

    def test_under_one_minute_is_just_now(self):
        self.assertEqual(time_ago_text(0), "たった今")
        self.assertEqual(time_ago_text(59), "たった今")

    def test_minutes_boundary(self):
        self.assertEqual(time_ago_text(60), "1 分前")
        self.assertEqual(time_ago_text(179), "2 分前")
        self.assertEqual(time_ago_text(3599), "59 分前")

    def test_hours_boundary(self):
        self.assertEqual(time_ago_text(3600), "1 時間前")
        self.assertEqual(time_ago_text(86399), "23 時間前")

    def test_days_boundary_and_large_value(self):
        self.assertEqual(time_ago_text(86400), "1 日前")
        self.assertEqual(time_ago_text(432000), "5 日前")

    # 拒否系: 負の値と型違いを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            time_ago_text(-1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            time_ago_text(True)
        with self.assertRaises(TypeError):
            time_ago_text(False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            time_ago_text(60.0)

    def test_str_and_none_raise_type_error(self):
        with self.assertRaises(TypeError):
            time_ago_text("60")
        with self.assertRaises(TypeError):
            time_ago_text(None)


if __name__ == "__main__":
    unittest.main()
