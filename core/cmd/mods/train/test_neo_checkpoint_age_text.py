import unittest

from neo_checkpoint_age_text import checkpoint_age_text


class CheckpointAgeTextTest(unittest.TestCase):
    # 正常系: 分・時間・日の各単位と境界の表示を確認する

    def test_zero_minutes(self):
        self.assertEqual(checkpoint_age_text(0), "0 分前")

    def test_just_under_one_hour_shows_minutes(self):
        self.assertEqual(checkpoint_age_text(59), "59 分前")

    def test_exactly_one_hour(self):
        self.assertEqual(checkpoint_age_text(60), "1 時間前")

    def test_hours_are_rounded_down(self):
        self.assertEqual(checkpoint_age_text(179), "2 時間前")

    def test_three_hours(self):
        self.assertEqual(checkpoint_age_text(180), "3 時間前")

    def test_just_under_one_day_shows_hours(self):
        self.assertEqual(checkpoint_age_text(1439), "23 時間前")

    def test_exactly_one_day(self):
        self.assertEqual(checkpoint_age_text(1440), "1 日前")

    def test_two_days(self):
        self.assertEqual(checkpoint_age_text(2880), "2 日前")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative_one(self):
        with self.assertRaises(ValueError):
            checkpoint_age_text(-1)

    def test_rejects_negative_day(self):
        with self.assertRaises(ValueError):
            checkpoint_age_text(-1440)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text(True)

    def test_rejects_false(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text(False)

    def test_rejects_integral_float(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text(1.0)

    def test_rejects_fractional_float(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text(12.5)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text("5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            checkpoint_age_text(None)
