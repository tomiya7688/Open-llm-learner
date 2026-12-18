import unittest

from neo_ckpt_name_text import neo_ckpt_name_text


class NeoCkptNameTextNormalTest(unittest.TestCase):
    # 正常系: 6 桁ゼロ埋めの名前を確認する

    def test_zero_step(self):
        self.assertEqual(neo_ckpt_name_text(0), "ckpt-000000")

    def test_small_step(self):
        self.assertEqual(neo_ckpt_name_text(1), "ckpt-000001")

    def test_example_123(self):
        self.assertEqual(neo_ckpt_name_text(123), "ckpt-000123")

    def test_six_digit_max(self):
        self.assertEqual(neo_ckpt_name_text(999999), "ckpt-999999")

    def test_seven_digits_not_truncated(self):
        self.assertEqual(neo_ckpt_name_text(1000000), "ckpt-1000000")

    def test_round_thousand(self):
        self.assertEqual(neo_ckpt_name_text(5000), "ckpt-005000")

    def test_prefix_is_ckpt(self):
        self.assertTrue(neo_ckpt_name_text(42).startswith("ckpt-"))

    def test_length_is_eleven_for_six_digits(self):
        self.assertEqual(len(neo_ckpt_name_text(42)), 11)

    def test_returns_str(self):
        self.assertIsInstance(neo_ckpt_name_text(7), str)


class NeoCkptNameTextErrorTest(unittest.TestCase):
    # 異常系: 型違いと負の番号を確認する

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text(1.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text(True)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text("123")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text(None)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_name_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_name_text(-1000)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text([1])

    def test_float_nan_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text(float("nan"))

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_name_text(False)


if __name__ == "__main__":
    unittest.main()
