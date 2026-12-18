import unittest

from neo_relative_time_text import neo_relative_time_text


class NeoRelativeTimeTextTest(unittest.TestCase):
    # 正常系: 0 日・1 日・それ以上の表示を確認する

    def test_zero_days_is_today(self):
        self.assertEqual(neo_relative_time_text(0), "今日")

    def test_one_day_is_yesterday(self):
        self.assertEqual(neo_relative_time_text(1), "昨日")

    def test_more_days_shows_count(self):
        self.assertEqual(neo_relative_time_text(2), "2 日前")
        self.assertEqual(neo_relative_time_text(30), "30 日前")

    # 拒否系: 負の日数と型違いを確認する

    def test_rejects_negative_days(self):
        with self.assertRaises(ValueError):
            neo_relative_time_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_relative_time_text(True)
        with self.assertRaises(TypeError):
            neo_relative_time_text(1.0)
