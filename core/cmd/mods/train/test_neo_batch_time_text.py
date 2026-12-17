import unittest

from neo_batch_time_text import batch_time_text


class BatchTimeTextTest(unittest.TestCase):
    # 正常系: 秒数の表示と小数第2位の丸めを確認する

    def test_shows_two_decimals(self):
        self.assertEqual(batch_time_text(0.42), "0.42 秒/バッチ")

    def test_integer_value_gets_two_decimals(self):
        self.assertEqual(batch_time_text(1), "1.00 秒/バッチ")

    def test_accepts_int_value(self):
        self.assertEqual(batch_time_text(3), "3.00 秒/バッチ")

    def test_small_value_rounds_to_zero_decimals(self):
        self.assertEqual(batch_time_text(0.001), "0.00 秒/バッチ")

    def test_value_just_below_one_rounds_to_one(self):
        self.assertEqual(batch_time_text(0.999), "1.00 秒/バッチ")

    def test_large_value(self):
        self.assertEqual(batch_time_text(100.0), "100.00 秒/バッチ")

    def test_half_value(self):
        self.assertEqual(batch_time_text(2.5), "2.50 秒/バッチ")

    def test_fraction_keeps_two_digits(self):
        self.assertEqual(batch_time_text(0.1), "0.10 秒/バッチ")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            batch_time_text(0)

    def test_rejects_negative_zero(self):
        with self.assertRaises(ValueError):
            batch_time_text(-0.0)

    def test_rejects_negative_value(self):
        with self.assertRaises(ValueError):
            batch_time_text(-1.0)

    def test_rejects_infinite_value(self):
        with self.assertRaises(ValueError):
            batch_time_text(float("inf"))

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            batch_time_text(float("nan"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            batch_time_text(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            batch_time_text("0.42")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            batch_time_text(None)
