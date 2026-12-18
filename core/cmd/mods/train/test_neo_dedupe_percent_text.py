import unittest

from neo_dedupe_percent_text import neo_dedupe_percent_text


class NeoDedupePercentTextTest(unittest.TestCase):
    # 正常系: 割合の計算と切り捨てを確認する

    def test_half_removed(self):
        self.assertEqual(neo_dedupe_percent_text(10, 5), "重複除去 50%")

    def test_nothing_removed(self):
        self.assertEqual(neo_dedupe_percent_text(10, 10), "重複除去 0%")

    def test_everything_removed(self):
        self.assertEqual(neo_dedupe_percent_text(10, 0), "重複除去 100%")

    def test_one_third_is_truncated_to_33(self):
        self.assertEqual(neo_dedupe_percent_text(3, 2), "重複除去 33%")

    def test_two_thirds_removed_is_truncated_to_66(self):
        self.assertEqual(neo_dedupe_percent_text(3, 1), "重複除去 66%")

    def test_single_item_no_removal(self):
        self.assertEqual(neo_dedupe_percent_text(1, 1), "重複除去 0%")

    def test_single_item_removed(self):
        self.assertEqual(neo_dedupe_percent_text(1, 0), "重複除去 100%")

    def test_large_counts(self):
        self.assertEqual(neo_dedupe_percent_text(1000000, 999999), "重複除去 0%")

    # 異常系: 範囲外と型違いを確認する

    def test_zero_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dedupe_percent_text(0, 0)

    def test_negative_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dedupe_percent_text(-5, 0)

    def test_negative_unique_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dedupe_percent_text(10, -1)

    def test_unique_above_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dedupe_percent_text(10, 11)

    def test_bool_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dedupe_percent_text(True, 1)

    def test_bool_unique_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dedupe_percent_text(10, False)

    def test_float_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dedupe_percent_text(10.0, 5)

    def test_string_unique_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dedupe_percent_text(10, "5")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dedupe_percent_text(None, 1)


if __name__ == "__main__":
    unittest.main()
