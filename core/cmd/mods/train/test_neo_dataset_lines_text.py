import unittest

from neo_dataset_lines_text import neo_dataset_lines_text


class NeoDatasetLinesTextTest(unittest.TestCase):
    # 正常系: 桁区切りと単位の表示を確認する

    def test_zero_lines(self):
        self.assertEqual(neo_dataset_lines_text(0), "0 行")

    def test_single_digit(self):
        self.assertEqual(neo_dataset_lines_text(7), "7 行")

    def test_three_digits_has_no_separator(self):
        self.assertEqual(neo_dataset_lines_text(999), "999 行")

    def test_four_digits_has_one_separator(self):
        self.assertEqual(neo_dataset_lines_text(1234), "1,234 行")

    def test_million_has_two_separators(self):
        self.assertEqual(neo_dataset_lines_text(1000000), "1,000,000 行")

    def test_exact_thousand(self):
        self.assertEqual(neo_dataset_lines_text(1000), "1,000 行")

    def test_return_type_is_str(self):
        self.assertIsInstance(neo_dataset_lines_text(5), str)

    def test_ends_with_unit(self):
        self.assertTrue(neo_dataset_lines_text(42).endswith(" 行"))

    # 異常系: 負の値と型違いを確認する

    def test_negative_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_lines_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_lines_text(-1000)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text(10.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text("10")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text(None)

    def test_bool_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text(True)

    def test_bool_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_lines_text([1])


if __name__ == "__main__":
    unittest.main()
