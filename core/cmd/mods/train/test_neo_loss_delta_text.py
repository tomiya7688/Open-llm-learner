import unittest

from neo_loss_delta_text import loss_delta_text


class LossDeltaTextTest(unittest.TestCase):
    # 正常系: 符号・桁数・丸めを確認する

    def test_negative_delta(self):
        self.assertEqual(loss_delta_text(1.0, 0.877), "-0.123")

    def test_positive_delta(self):
        self.assertEqual(loss_delta_text(0.5, 0.55), "+0.050")

    def test_zero_delta(self):
        self.assertEqual(loss_delta_text(2.0, 2.0), "+0.000")

    def test_rounds_to_three_decimals(self):
        self.assertEqual(loss_delta_text(0.0, 0.1234), "+0.123")

    def test_tiny_negative_is_not_negative_zero(self):
        self.assertEqual(loss_delta_text(0.0, -0.0001), "+0.000")

    def test_accepts_int(self):
        self.assertEqual(loss_delta_text(3, 1), "-2.000")

    def test_large_values(self):
        self.assertEqual(loss_delta_text(100.0, 99.5), "-0.500")

    def test_negative_prev_to_positive_curr(self):
        self.assertEqual(loss_delta_text(-1.0, 1.0), "+2.000")

    # 拒否系: 型違いと非有限値を確認する

    def test_bool_prev_is_type_error(self):
        with self.assertRaises(TypeError):
            loss_delta_text(True, 1.0)

    def test_bool_curr_is_type_error(self):
        with self.assertRaises(TypeError):
            loss_delta_text(1.0, False)

    def test_string_is_type_error(self):
        with self.assertRaises(TypeError):
            loss_delta_text("1.0", 1.0)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            loss_delta_text(None, 1.0)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            loss_delta_text(1.0, [1.0])

    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            loss_delta_text(float("nan"), 1.0)

    def test_inf_curr_is_value_error(self):
        with self.assertRaises(ValueError):
            loss_delta_text(1.0, float("inf"))

    def test_negative_inf_prev_is_value_error(self):
        with self.assertRaises(ValueError):
            loss_delta_text(float("-inf"), 1.0)


if __name__ == "__main__":
    unittest.main()
