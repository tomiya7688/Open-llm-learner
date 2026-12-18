import unittest

from neo_data_line_count_text_u9341 import neo_data_line_count_text_u9341


class NeoDataLineCountTextU9341Test(unittest.TestCase):
    def test_zero_is_no_data(self):
        self.assertEqual(neo_data_line_count_text_u9341(0), "データなし")

    def test_positive_count(self):
        self.assertEqual(neo_data_line_count_text_u9341(1), "1 行")
        self.assertEqual(neo_data_line_count_text_u9341(1234), "1234 行")

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_line_count_text_u9341(-1)

    def test_type_errors(self):
        for bad in (1.0, "1", None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_data_line_count_text_u9341(bad)


if __name__ == "__main__":
    unittest.main()
