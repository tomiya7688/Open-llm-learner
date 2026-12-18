import unittest

from neo_weekday_label_text import neo_weekday_label_text


class NeoWeekdayLabelTextTest(unittest.TestCase):
    # 正常系: 0 が月曜で、各曜日が正しい一文字になることを確認する

    def test_monday_is_zero(self):
        self.assertEqual(neo_weekday_label_text(0), "月")

    def test_sunday_is_six(self):
        self.assertEqual(neo_weekday_label_text(6), "日")

    def test_tuesday(self):
        self.assertEqual(neo_weekday_label_text(1), "火")

    def test_wednesday(self):
        self.assertEqual(neo_weekday_label_text(2), "水")

    def test_thursday(self):
        self.assertEqual(neo_weekday_label_text(3), "木")

    def test_friday(self):
        self.assertEqual(neo_weekday_label_text(4), "金")

    def test_saturday(self):
        self.assertEqual(neo_weekday_label_text(5), "土")

    def test_all_days_in_order(self):
        labels = "".join(neo_weekday_label_text(n) for n in range(7))
        self.assertEqual(labels, "月火水木金土日")

    def test_returns_single_character_str(self):
        result = neo_weekday_label_text(3)
        self.assertIsInstance(result, str)
        self.assertEqual(len(result), 1)

    # 異常系: 範囲外と型違い（bool を含む）を確認する

    def test_rejects_negative_value(self):
        with self.assertRaises(ValueError):
            neo_weekday_label_text(-1)

    def test_rejects_seven(self):
        with self.assertRaises(ValueError):
            neo_weekday_label_text(7)

    def test_rejects_large_value(self):
        with self.assertRaises(ValueError):
            neo_weekday_label_text(100)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            neo_weekday_label_text(True)

    def test_rejects_false(self):
        with self.assertRaises(TypeError):
            neo_weekday_label_text(False)

    def test_rejects_str_digit(self):
        with self.assertRaises(TypeError):
            neo_weekday_label_text("0")

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_weekday_label_text(1.0)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_weekday_label_text(None)


if __name__ == "__main__":
    unittest.main()
