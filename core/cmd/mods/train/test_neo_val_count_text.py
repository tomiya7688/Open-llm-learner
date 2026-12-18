import unittest

from neo_val_count_text import val_count_text


class TestValCountTextNormal(unittest.TestCase):
    # 正常系: 件数と割合から検証件数の文字列を作る

    def test_basic(self):
        self.assertEqual(val_count_text(10, 0.3), "検証 3 件")

    def test_decimal_exact_floor(self):
        self.assertEqual(val_count_text(100, 0.29), "検証 29 件")

    def test_zero_count(self):
        self.assertEqual(val_count_text(0, 0.5), "検証 0 件")

    def test_ratio_one(self):
        self.assertEqual(val_count_text(7, 1.0), "検証 7 件")

    def test_ratio_zero(self):
        self.assertEqual(val_count_text(7, 0), "検証 0 件")

    def test_floor_down(self):
        self.assertEqual(val_count_text(5, 0.99), "検証 4 件")

    def test_int_ratio(self):
        self.assertEqual(val_count_text(3, 1), "検証 3 件")

    def test_small_ratio_floors_to_zero(self):
        self.assertEqual(val_count_text(1000, 0.0001), "検証 0 件")

    def test_half(self):
        self.assertEqual(val_count_text(12, 0.5), "検証 6 件")


class TestValCountTextErrors(unittest.TestCase):
    # 異常系: 型違いは TypeError、範囲外は ValueError

    def test_count_str_type_error(self):
        with self.assertRaises(TypeError):
            val_count_text("3", 0.5)

    def test_count_bool_type_error(self):
        with self.assertRaises(TypeError):
            val_count_text(True, 0.5)

    def test_count_float_type_error(self):
        with self.assertRaises(TypeError):
            val_count_text(1.0, 0.5)

    def test_ratio_str_type_error(self):
        with self.assertRaises(TypeError):
            val_count_text(3, "0.5")

    def test_ratio_bool_type_error(self):
        with self.assertRaises(TypeError):
            val_count_text(3, True)

    def test_negative_count_value_error(self):
        with self.assertRaises(ValueError):
            val_count_text(-1, 0.5)

    def test_ratio_above_one_value_error(self):
        with self.assertRaises(ValueError):
            val_count_text(3, 1.1)

    def test_ratio_negative_value_error(self):
        with self.assertRaises(ValueError):
            val_count_text(3, -0.1)

    def test_ratio_nan_value_error(self):
        with self.assertRaises(ValueError):
            val_count_text(3, float("nan"))

    def test_ratio_inf_value_error(self):
        with self.assertRaises(ValueError):
            val_count_text(3, float("inf"))


if __name__ == "__main__":
    unittest.main()
