import unittest

from neo_ckpt_total_gb_text import neo_ckpt_total_gb_text as f


# 正常系と異常系を確かめる試験（チェックポイント合計の表示）
class TestNeoCkptTotalGbText(unittest.TestCase):
    def test_empty_list_is_zero(self):
        self.assertEqual(f([]), "合計 0.0 GB")

    def test_single_value(self):
        self.assertEqual(f([1.0]), "合計 1.0 GB")

    def test_half_rounds_up(self):
        self.assertEqual(f([1.25, 2.5]), "合計 3.8 GB")

    def test_float_error_is_absorbed(self):
        self.assertEqual(f([0.1, 0.2]), "合計 0.3 GB")

    def test_integers_are_summed(self):
        self.assertEqual(f([1, 2, 3]), "合計 6.0 GB")

    def test_small_value_rounds_up_to_one_tenth(self):
        self.assertEqual(f([0.05]), "合計 0.1 GB")

    def test_two_values_with_half_rounding(self):
        self.assertEqual(f([2.25, 0.5]), "合計 2.8 GB")

    def test_large_values(self):
        self.assertEqual(f([100.0, 200.5]), "合計 300.5 GB")

    def test_int_and_fraction_rounds_half_up(self):
        self.assertEqual(f([7, 0.25]), "合計 7.3 GB")

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            f("abc")

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            f((1.0, 2.0))

    def test_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            f([1.0, "2"])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            f([True])

    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            f([None])

    def test_negative_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            f([1.0, -0.5])

    def test_nan_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            f([float("nan")])

    def test_infinite_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            f([float("inf")])


if __name__ == "__main__":
    unittest.main()
