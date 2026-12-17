import unittest

from neo_sample_rate_text import sample_rate_line


class SampleRateLineTest(unittest.TestCase):
    # {"責務": {"SampleRateLineTest": "sample_rate_line の表示と拒否する入力を試験する"}}

    # 正常系: 表示形式と丸めを確認する

    def test_formats_one_decimal(self):
        self.assertEqual(sample_rate_line(12.5), "12.5 サンプル/秒")

    def test_zero_is_allowed(self):
        self.assertEqual(sample_rate_line(0), "0.0 サンプル/秒")

    def test_int_is_accepted(self):
        self.assertEqual(sample_rate_line(3), "3.0 サンプル/秒")

    def test_rounds_to_one_decimal(self):
        self.assertEqual(sample_rate_line(99.94), "99.9 サンプル/秒")

    def test_small_value_rounds_to_zero(self):
        self.assertEqual(sample_rate_line(0.04), "0.0 サンプル/秒")

    def test_large_value(self):
        self.assertEqual(sample_rate_line(1000.0), "1000.0 サンプル/秒")

    def test_unit_suffix_is_always_present(self):
        self.assertTrue(sample_rate_line(7.0).endswith("サンプル/秒"))

    def test_returns_str(self):
        self.assertIsInstance(sample_rate_line(1.0), str)

    # 異常系: 負・非有限は ValueError、型違いは TypeError

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_rate_line(-1.0)

    def test_small_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_rate_line(-0.1)

    def test_nan_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_rate_line(float("nan"))

    def test_positive_infinity_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_rate_line(float("inf"))

    def test_negative_infinity_is_rejected(self):
        with self.assertRaises(ValueError):
            sample_rate_line(float("-inf"))

    def test_bool_true_is_rejected(self):
        with self.assertRaises(TypeError):
            sample_rate_line(True)

    def test_bool_false_is_rejected(self):
        with self.assertRaises(TypeError):
            sample_rate_line(False)

    def test_str_and_none_are_rejected(self):
        with self.assertRaises(TypeError):
            sample_rate_line("12")
        with self.assertRaises(TypeError):
            sample_rate_line(None)


if __name__ == "__main__":
    unittest.main()
