import unittest

from neo_weekday_text import weekday_text


class WeekdayTextTest(unittest.TestCase):
    # 正常系: 曜日名の対応と週の並びを確認する

    def test_returns_japanese_weekday(self):
        self.assertEqual(weekday_text("2026-01-05"), "月曜日")
        self.assertEqual(weekday_text("2026-12-17"), "木曜日")

    def test_week_runs_monday_to_sunday(self):
        dates = [f"2026-01-{day:02d}" for day in range(5, 12)]
        names = [weekday_text(d) for d in dates]
        self.assertEqual(names, ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"])

    # 境界値: 年またぎと閏年を確認する

    def test_year_boundaries(self):
        self.assertEqual(weekday_text("2026-01-01"), "木曜日")
        self.assertEqual(weekday_text("2026-12-31"), "木曜日")

    def test_leap_day_is_valid(self):
        self.assertEqual(weekday_text("2024-02-29"), "木曜日")

    # 値エラー: 実在しない日付と形式違いを確認する

    def test_rejects_nonexistent_dates(self):
        for bad in ["2026-02-30", "2025-02-29", "2026-13-01", "2026-00-10"]:
            with self.assertRaises(ValueError, msg=bad):
                weekday_text(bad)

    def test_rejects_wrong_format(self):
        for bad in ["2026/01/05", "20260105", " 2026-01-05", "2026-01-05\n", "26-01-05", ""]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                weekday_text(bad)

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        for bad in [None, 20260105, b"2026-01-05"]:
            with self.assertRaises(TypeError, msg=repr(bad)):
                weekday_text(bad)


if __name__ == "__main__":
    unittest.main()
