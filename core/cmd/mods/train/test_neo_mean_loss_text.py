import unittest

from neo_mean_loss_text import mean_loss_text


class MeanLossTextTest(unittest.TestCase):
    # 正常系: 平均の計算と小数第4位の表示を確認する

    def test_single_value(self):
        self.assertEqual(mean_loss_text([1.0]), "1.0000")

    def test_two_ints(self):
        self.assertEqual(mean_loss_text([1, 2]), "1.5000")

    def test_three_floats_rounding_error_is_hidden(self):
        self.assertEqual(mean_loss_text([0.1, 0.2, 0.3]), "0.2000")

    def test_four_ints(self):
        self.assertEqual(mean_loss_text([1, 2, 3, 4]), "2.5000")

    def test_zero_mean(self):
        self.assertEqual(mean_loss_text([-1.0, 1.0]), "0.0000")

    def test_negative_mean(self):
        self.assertEqual(mean_loss_text([-1, 0]), "-0.5000")

    def test_repeating_fraction_is_rounded(self):
        self.assertEqual(mean_loss_text([1 / 3]), "0.3333")

    def test_mixed_int_and_float(self):
        self.assertEqual(mean_loss_text([2.5, 3.5]), "3.0000")

    # 異常系: 空のリストと型違いを確認する

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            mean_loss_text([])

    def test_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text(["1.0"])

    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text([None])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text([True])

    def test_mixed_with_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text([1, "2"])

    def test_nested_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text([[1]])

    def test_none_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text(None)

    def test_tuple_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            mean_loss_text((1, 2))


if __name__ == "__main__":
    unittest.main()
