import unittest

from neo_date_text import date_text


class DateTextTest(unittest.TestCase):
    # 正常系: 存在する日付の表示を確認する

    def test_formats_existing_date(self):
        self.assertEqual(date_text("2026-12-17"), {"ok": True, "text": "2026年12月17日"})

    def test_removes_leading_zero_in_month_and_day(self):
        self.assertEqual(date_text("2026-01-05"), {"ok": True, "text": "2026年1月5日"})

    # 境界値: 閏年と月末の日数を確認する

    def test_leap_day_in_leap_year(self):
        self.assertEqual(date_text("2024-02-29")["ok"], True)
        self.assertEqual(date_text("2000-02-29")["ok"], True)

    def test_feb_29_in_common_year_is_rejected(self):
        result = date_text("2026-02-29")
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")
        self.assertEqual(len(result["problems"]), 1)

    def test_century_year_not_leap(self):
        self.assertFalse(date_text("1900-02-29")["ok"])

    def test_month_end_boundaries(self):
        self.assertTrue(date_text("2026-04-30")["ok"])
        self.assertFalse(date_text("2026-04-31")["ok"])

    # 拒否系: 形式違いと範囲外の月・日を確認する

    def test_wrong_format_is_reported_not_raised(self):
        result = date_text("2026/12/17")
        self.assertFalse(result["ok"])
        self.assertIn("YYYY-MM-DD", result["problems"][0])

    def test_month_and_day_out_of_range(self):
        self.assertFalse(date_text("2026-13-01")["ok"])
        self.assertFalse(date_text("2026-00-10")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            date_text(20261217)
        with self.assertRaises(TypeError):
            date_text(None)


if __name__ == "__main__":
    unittest.main()
