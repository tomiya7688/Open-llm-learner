import unittest

from neo_data_line_count_text import neo_data_line_count_text


class NeoDataLineCountTextTest(unittest.TestCase):
    # 正常系: 桁区切りと単位を確かめる

    def test_small_count(self):
        self.assertEqual(neo_data_line_count_text(42), "42 行")

    def test_thousands_separator(self):
        self.assertEqual(neo_data_line_count_text(1234), "1,234 行")

    def test_millions_separator(self):
        self.assertEqual(neo_data_line_count_text(12345678), "12,345,678 行")

    # 境界: 0 の値

    def test_boundary_zero(self):
        self.assertEqual(neo_data_line_count_text(0), "0 行")

    def test_boundary_999_has_no_separator(self):
        self.assertEqual(neo_data_line_count_text(999), "999 行")

    # 型エラー・範囲エラー

    def test_type_error_for_float(self):
        with self.assertRaises(TypeError):
            neo_data_line_count_text(1.0)

    def test_type_error_for_str(self):
        with self.assertRaises(TypeError):
            neo_data_line_count_text("10")

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_line_count_text(True)

    def test_value_error_for_negative(self):
        with self.assertRaises(ValueError):
            neo_data_line_count_text(-1)
