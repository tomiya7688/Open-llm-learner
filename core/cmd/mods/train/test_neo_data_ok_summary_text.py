import unittest

from neo_data_ok_summary_text import neo_data_ok_summary_text


class TestNeoDataOkSummaryText(unittest.TestCase):
    def test_no_problems(self):
        self.assertEqual(neo_data_ok_summary_text(100, 0), "問題なし（100 件）")

    def test_with_problems(self):
        self.assertEqual(neo_data_ok_summary_text(100, 3), "問題 3 件（100 件）")

    def test_boundaries(self):
        self.assertEqual(neo_data_ok_summary_text(0, 0), "問題なし（0 件）")
        self.assertEqual(neo_data_ok_summary_text(5, 5), "問題 5 件（5 件）")

    def test_problems_over_count_raises(self):
        with self.assertRaises(ValueError):
            neo_data_ok_summary_text(3, 4)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_data_ok_summary_text(-1, 0)
        with self.assertRaises(ValueError):
            neo_data_ok_summary_text(3, -1)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_data_ok_summary_text(True, 0)
        with self.assertRaises(TypeError):
            neo_data_ok_summary_text(3, 1.0)
        with self.assertRaises(TypeError):
            neo_data_ok_summary_text("3", 0)


if __name__ == "__main__":
    unittest.main()
