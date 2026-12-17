import unittest

from neo_weekday_mask_text import neo_weekday_mask_text


class NeoWeekdayMaskTextTest(unittest.TestCase):
    # 正常系: 曜日の表示、空、重複、並び順を確認する

    def test_monday_to_wednesday(self):
        self.assertEqual(neo_weekday_mask_text([0, 1, 2]), "月・火・水")

    def test_empty_is_no_day(self):
        self.assertEqual(neo_weekday_mask_text([]), "毎日なし")

    def test_sunday_only(self):
        self.assertEqual(neo_weekday_mask_text([6]), "日")

    def test_duplicates_are_removed(self):
        self.assertEqual(neo_weekday_mask_text([4, 0, 4]), "月・金")

    def test_unsorted_input_is_sorted(self):
        self.assertEqual(neo_weekday_mask_text([2, 0, 1]), "月・火・水")

    def test_all_days(self):
        self.assertEqual(
            neo_weekday_mask_text([0, 1, 2, 3, 4, 5, 6]),
            "月・火・水・木・金・土・日",
        )

    def test_weekend(self):
        self.assertEqual(neo_weekday_mask_text([5, 6]), "土・日")

    def test_returns_str(self):
        self.assertIsInstance(neo_weekday_mask_text([3]), str)

    # 拒否系: 範囲外と型違いを確認する

    def test_seven_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_weekday_mask_text([7])

    def test_minus_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_weekday_mask_text([-1])

    def test_one_bad_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_weekday_mask_text([0, 9])

    def test_string_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text("月")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text(None)

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text((0, 1))

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text([True])

    def test_float_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text([1.0])

    def test_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_weekday_mask_text(["0"])


if __name__ == "__main__":
    unittest.main()
