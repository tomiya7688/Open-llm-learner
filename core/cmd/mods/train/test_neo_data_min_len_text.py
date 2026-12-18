import unittest

from neo_data_min_len_text import neo_data_min_len_text


class NeoDataMinLenTextTest(unittest.TestCase):
    # 正常系: 「N〜M 文字」

    def test_typical_range(self):
        self.assertEqual(neo_data_min_len_text(1, 10), "1〜10 文字")

    def test_equal_range(self):
        self.assertEqual(neo_data_min_len_text(7, 7), "7〜7 文字")

    # 異常系

    def test_value_error_when_min_greater_than_max(self):
        with self.assertRaises(ValueError):
            neo_data_min_len_text(10, 3)

    def test_value_error_when_below_one(self):
        with self.assertRaises(ValueError):
            neo_data_min_len_text(0, 3)

    def test_type_error_for_str(self):
        with self.assertRaises(TypeError):
            neo_data_min_len_text("1", 3)

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_min_len_text(True, 3)


if __name__ == "__main__":
    unittest.main()
