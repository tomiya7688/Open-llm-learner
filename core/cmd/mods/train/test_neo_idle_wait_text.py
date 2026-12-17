import unittest

from neo_idle_wait_text import idle_wait_text


class IdleWaitTextTest(unittest.TestCase):
    # 正常系: 分と秒の表示を確認する

    def test_zero_seconds(self):
        self.assertEqual(idle_wait_text(0), "待機 0 分 0 秒")

    def test_one_and_a_half_minutes(self):
        self.assertEqual(idle_wait_text(90), "待機 1 分 30 秒")

    def test_under_one_minute(self):
        self.assertEqual(idle_wait_text(59), "待機 0 分 59 秒")

    def test_exactly_one_minute(self):
        self.assertEqual(idle_wait_text(60), "待機 1 分 0 秒")

    def test_one_second(self):
        self.assertEqual(idle_wait_text(1), "待機 0 分 1 秒")

    def test_one_hour_is_shown_in_minutes(self):
        self.assertEqual(idle_wait_text(3600), "待機 60 分 0 秒")

    def test_minutes_and_seconds_mixed(self):
        self.assertEqual(idle_wait_text(3661), "待機 61 分 1 秒")

    def test_two_hours_and_five_seconds(self):
        self.assertEqual(idle_wait_text(7205), "待機 120 分 5 秒")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative_one(self):
        with self.assertRaises(ValueError):
            idle_wait_text(-1)

    def test_rejects_negative_minutes(self):
        with self.assertRaises(ValueError):
            idle_wait_text(-60)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            idle_wait_text(True)

    def test_rejects_false(self):
        with self.assertRaises(TypeError):
            idle_wait_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            idle_wait_text(1.5)

    def test_rejects_integral_float(self):
        with self.assertRaises(TypeError):
            idle_wait_text(10.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            idle_wait_text("10")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            idle_wait_text(None)
