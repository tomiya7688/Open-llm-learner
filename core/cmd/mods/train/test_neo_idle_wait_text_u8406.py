import unittest

from neo_idle_wait_text_u8406 import neo_idle_wait_text_u8406 as f


# 正常系と異常系を確かめる試験（待機秒数の表示）
class TestNeoIdleWaitTextU8406(unittest.TestCase):
    def test_zero_seconds(self):
        self.assertEqual(f(0), "00分00秒")

    def test_single_digit_seconds_are_padded(self):
        self.assertEqual(f(5), "00分05秒")

    def test_just_under_one_minute(self):
        self.assertEqual(f(59), "00分59秒")

    def test_exactly_one_minute(self):
        self.assertEqual(f(60), "01分00秒")

    def test_one_minute_one_second(self):
        self.assertEqual(f(61), "01分01秒")

    def test_two_minutes_five_seconds(self):
        self.assertEqual(f(125), "02分05秒")

    def test_just_under_one_hour(self):
        self.assertEqual(f(3599), "59分59秒")

    def test_exactly_one_hour_keeps_minutes_over_two_digits(self):
        self.assertEqual(f(3600), "60分00秒")

    def test_over_one_hundred_minutes(self):
        self.assertEqual(f(6000), "100分00秒")

    def test_negative_seconds_raise_value_error(self):
        with self.assertRaises(ValueError):
            f(-1)

    def test_large_negative_seconds_raise_value_error(self):
        with self.assertRaises(ValueError):
            f(-3600)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1.5)

    def test_float_integer_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(2.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            f("5")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(None)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(False)


if __name__ == "__main__":
    unittest.main()
