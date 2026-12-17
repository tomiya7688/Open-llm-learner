import unittest

from neo_best_gap_text import best_gap_text


class BestGapTextTest(unittest.TestCase):
    # 正常系: 正の差の表示と、最良を更新した時の表示を確認する

    def test_positive_gap_three_decimals(self):
        self.assertEqual(best_gap_text(1.25, 1.0), "最良より +0.250")

    def test_positive_gap_whole_number(self):
        self.assertEqual(best_gap_text(2.0, 1.0), "最良より +1.000")

    def test_equal_loss_updates_best(self):
        self.assertEqual(best_gap_text(1.0, 1.0), "最良を更新")

    def test_lower_loss_updates_best(self):
        self.assertEqual(best_gap_text(0.5, 1.0), "最良を更新")

    def test_zero_losses_update_best(self):
        self.assertEqual(best_gap_text(0.0, 0.0), "最良を更新")

    def test_small_gap_rounds_to_third_decimal(self):
        self.assertEqual(best_gap_text(1.23456, 1.0), "最良より +0.235")

    def test_int_inputs_are_accepted(self):
        self.assertEqual(best_gap_text(3, 1), "最良より +2.000")

    def test_negative_losses_gap(self):
        self.assertEqual(best_gap_text(-1.0, -2.0), "最良より +1.000")

    # 異常系: 型違いと非有限の値を確認する

    def test_none_current_raises_type_error(self):
        with self.assertRaises(TypeError):
            best_gap_text(None, 1.0)

    def test_none_best_raises_type_error(self):
        with self.assertRaises(TypeError):
            best_gap_text(1.0, None)

    def test_str_current_raises_type_error(self):
        with self.assertRaises(TypeError):
            best_gap_text("1.0", 1.0)

    def test_bool_best_raises_type_error(self):
        with self.assertRaises(TypeError):
            best_gap_text(1.0, True)

    def test_bool_current_raises_type_error(self):
        with self.assertRaises(TypeError):
            best_gap_text(False, 1.0)

    def test_nan_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            best_gap_text(float("nan"), 1.0)

    def test_inf_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            best_gap_text(float("inf"), 1.0)

    def test_negative_inf_best_raises_value_error(self):
        with self.assertRaises(ValueError):
            best_gap_text(1.0, float("-inf"))


if __name__ == "__main__":
    unittest.main()
