import unittest

from neo_avg_gain_text import avg_gain_text


class AvgGainTextTest(unittest.TestCase):
    # 正常系: 平均の改善量の表示と小数の丸めを確認する

    def test_decreasing_losses_show_negative_gain(self):
        self.assertEqual(avg_gain_text([1.0, 0.988]), "平均 -0.012/ステップ")

    def test_average_over_several_steps(self):
        self.assertEqual(avg_gain_text([1.0, 0.9, 0.8]), "平均 -0.100/ステップ")

    def test_increasing_losses_show_positive_gain(self):
        self.assertEqual(avg_gain_text([0.5, 0.6]), "平均 0.100/ステップ")

    def test_flat_losses_show_zero(self):
        self.assertEqual(avg_gain_text([0.5, 0.5, 0.5]), "平均 0.000/ステップ")

    def test_rounds_to_third_decimal(self):
        self.assertEqual(avg_gain_text([0.0, -0.0014]), "平均 -0.001/ステップ")

    def test_accepts_int_values(self):
        self.assertEqual(avg_gain_text([2, 0]), "平均 -2.000/ステップ")

    def test_negative_zero_is_shown_as_zero(self):
        self.assertEqual(avg_gain_text([0.0, -0.0001]), "平均 0.000/ステップ")

    def test_uses_first_and_last_values(self):
        self.assertEqual(avg_gain_text([9.0, 1.0, 5.0, 3.0]), "平均 -2.000/ステップ")

    # 拒否系: 件数・型・範囲の違いを確認する

    def test_rejects_single_value(self):
        with self.assertRaises(ValueError):
            avg_gain_text([1.0])

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            avg_gain_text([])

    def test_rejects_non_list_input(self):
        with self.assertRaises(TypeError):
            avg_gain_text((1.0, 0.9))
        with self.assertRaises(TypeError):
            avg_gain_text(None)

    def test_rejects_bool_element(self):
        with self.assertRaises(TypeError):
            avg_gain_text([True, 0.5])

    def test_rejects_string_element(self):
        with self.assertRaises(TypeError):
            avg_gain_text([1.0, "0.9"])

    def test_rejects_infinite_element(self):
        with self.assertRaises(ValueError):
            avg_gain_text([1.0, float("inf")])

    def test_rejects_nan_element(self):
        with self.assertRaises(ValueError):
            avg_gain_text([float("nan"), 0.5])

    def test_rejects_string_as_whole_input(self):
        with self.assertRaises(TypeError):
            avg_gain_text("1.0,0.9")
