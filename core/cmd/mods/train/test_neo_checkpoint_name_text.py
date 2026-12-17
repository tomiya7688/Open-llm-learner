import unittest

from neo_checkpoint_name_text import checkpoint_name_text


class CheckpointNameTextTest(unittest.TestCase):
    # 正常系: ゼロ埋めと桁の境界を確認する

    def test_zero_step(self):
        self.assertEqual(checkpoint_name_text(0), "ckpt-000000")

    def test_typical_step(self):
        self.assertEqual(checkpoint_name_text(120), "ckpt-000120")

    def test_single_digit_step(self):
        self.assertEqual(checkpoint_name_text(1), "ckpt-000001")

    def test_two_digit_step(self):
        self.assertEqual(checkpoint_name_text(42), "ckpt-000042")

    def test_six_digit_step(self):
        self.assertEqual(checkpoint_name_text(100000), "ckpt-100000")

    def test_largest_six_digit_step(self):
        self.assertEqual(checkpoint_name_text(999999), "ckpt-999999")

    def test_seven_digit_step_keeps_all_digits(self):
        self.assertEqual(checkpoint_name_text(1000000), "ckpt-1000000")

    def test_seven_step(self):
        self.assertEqual(checkpoint_name_text(7), "ckpt-000007")

    # 拒否系: 負の値と型違いを確認する

    def test_negative_one_is_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_name_text(-1)

    def test_large_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_name_text(-1000)

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text(1.0)

    def test_fractional_float_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text(2.5)

    def test_bool_true_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text(True)

    def test_bool_false_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text(False)

    def test_string_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text("120")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name_text(None)


if __name__ == "__main__":
    unittest.main()
