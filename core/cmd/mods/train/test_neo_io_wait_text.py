import unittest

from neo_io_wait_text import io_wait_text


class IoWaitTextTest(unittest.TestCase):
    # 正常系: 百分率の表示と四捨五入を確認する

    def test_typical_ratio(self):
        self.assertEqual(io_wait_text(0.12), "I/O 待ち 12%")

    def test_zero_is_zero_percent(self):
        self.assertEqual(io_wait_text(0.0), "I/O 待ち 0%")

    def test_one_is_hundred_percent(self):
        self.assertEqual(io_wait_text(1.0), "I/O 待ち 100%")

    def test_int_one_is_hundred_percent(self):
        self.assertEqual(io_wait_text(1), "I/O 待ち 100%")

    def test_half(self):
        self.assertEqual(io_wait_text(0.5), "I/O 待ち 50%")

    def test_half_percent_rounds_up(self):
        self.assertEqual(io_wait_text(0.125), "I/O 待ち 13%")

    def test_tiny_ratio_rounds_down_to_zero(self):
        self.assertEqual(io_wait_text(0.004), "I/O 待ち 0%")

    def test_just_below_one_rounds_to_hundred(self):
        self.assertEqual(io_wait_text(0.999), "I/O 待ち 100%")

    def test_twenty_percent(self):
        self.assertEqual(io_wait_text(0.2), "I/O 待ち 20%")

    # 拒否系: 範囲外・有限でない値・型違いを確認する

    def test_negative_ratio_raises_value_error(self):
        with self.assertRaises(ValueError):
            io_wait_text(-0.01)

    def test_above_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            io_wait_text(1.01)

    def test_negative_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            io_wait_text(-1)

    def test_infinite_raises_value_error(self):
        with self.assertRaises(ValueError):
            io_wait_text(float("inf"))

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            io_wait_text(float("nan"))

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            io_wait_text(True)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            io_wait_text("0.1")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            io_wait_text([0.5])
