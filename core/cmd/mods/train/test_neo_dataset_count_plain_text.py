import unittest

from neo_dataset_count_plain_text import neo_dataset_count_text


class NeoDatasetCountTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りと「件」の付与を確認する

    def test_zero_count(self):
        self.assertEqual(neo_dataset_count_text(0), "0 件")

    def test_small_count_without_separator(self):
        self.assertEqual(neo_dataset_count_text(7), "7 件")

    def test_three_digit_count(self):
        self.assertEqual(neo_dataset_count_text(999), "999 件")

    def test_thousand_gets_separator(self):
        self.assertEqual(neo_dataset_count_text(1234), "1,234 件")

    def test_million_gets_two_separators(self):
        self.assertEqual(neo_dataset_count_text(1234567), "1,234,567 件")

    def test_exact_thousand(self):
        self.assertEqual(neo_dataset_count_text(1000), "1,000 件")

    def test_ten_thousand(self):
        self.assertEqual(neo_dataset_count_text(10000), "10,000 件")

    def test_large_count(self):
        self.assertEqual(neo_dataset_count_text(987654321), "987,654,321 件")

    # 異常系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_dataset_count_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_dataset_count_text(-1000)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text(1.5)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text("100")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text(None)

    def test_rejects_integral_float(self):
        with self.assertRaises(TypeError):
            neo_dataset_count_text(100.0)


if __name__ == "__main__":
    unittest.main()
