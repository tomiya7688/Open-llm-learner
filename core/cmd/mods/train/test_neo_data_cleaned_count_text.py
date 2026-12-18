import unittest

from neo_data_cleaned_count_text import neo_data_cleaned_count_text


class TestNeoDataCleanedCountText(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(neo_data_cleaned_count_text(5, 200), "5 件（2.5%）を除外")

    def test_zero_removed(self):
        self.assertEqual(neo_data_cleaned_count_text(0, 10), "0 件（0.0%）を除外")

    def test_boundary_all_removed(self):
        self.assertEqual(neo_data_cleaned_count_text(10, 10), "10 件（100.0%）を除外")

    def test_boundary_total_one(self):
        self.assertEqual(neo_data_cleaned_count_text(1, 1), "1 件（100.0%）を除外")

    def test_removed_over_total_raises(self):
        with self.assertRaises(ValueError):
            neo_data_cleaned_count_text(11, 10)

    def test_range_errors(self):
        with self.assertRaises(ValueError):
            neo_data_cleaned_count_text(-1, 10)
        with self.assertRaises(ValueError):
            neo_data_cleaned_count_text(0, 0)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_data_cleaned_count_text(True, 10)
        with self.assertRaises(TypeError):
            neo_data_cleaned_count_text(1, 10.0)
        with self.assertRaises(TypeError):
            neo_data_cleaned_count_text("1", 10)


if __name__ == "__main__":
    unittest.main()
