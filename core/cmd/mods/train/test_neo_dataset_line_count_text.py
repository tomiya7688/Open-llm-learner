import unittest

from neo_dataset_line_count_text import neo_dataset_line_count_text


class NeoDatasetLineCountTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りの「N 行」になることを確認する

    def test_formats_with_thousands_separator(self):
        self.assertEqual(neo_dataset_line_count_text(0), "0 行")
        self.assertEqual(neo_dataset_line_count_text(999), "999 行")
        self.assertEqual(neo_dataset_line_count_text(1234567), "1,234,567 行")

    # 範囲境界: 0 は ok、-1 は ValueError になることを確認する

    def test_negative_raises_value_error(self):
        self.assertEqual(neo_dataset_line_count_text(0), "0 行")
        with self.assertRaises(ValueError):
            neo_dataset_line_count_text(-1)

    # 型エラー: bool と int 以外を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_dataset_line_count_text(True)
        with self.assertRaises(TypeError):
            neo_dataset_line_count_text(1.0)
