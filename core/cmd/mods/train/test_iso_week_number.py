# iso_week_number（U5321）の試験。代表的な日付・不正な入力・表示の形を確かめる。
import unittest

from iso_week_number import format_week, iso_week_number


class IsoWeekNumberTest(unittest.TestCase):
    # 正常な日付の週番号を、ISO 8601 の定義どおりに確かめる
    def test_normal_dates(self):
        # 2026-01-01 は木曜日なので第一週
        self.assertEqual(iso_week_number("2026-01-01"), 1)
        # 2026-12-17 は木曜日、ISO 週番号は 51
        self.assertEqual(iso_week_number("2026-12-17"), 51)
        # 2021-01-01 は金曜日で、前年の最終週（2020 年の第 53 週）に属する
        self.assertEqual(iso_week_number("2021-01-01"), 53)
        # 2024-12-30 は月曜日で、2025 年の第一週に属する（年またぎ）
        self.assertEqual(iso_week_number("2024-12-30"), 1)

    # 不正な書式・存在しない日付・型違いは ValueError
    def test_invalid_input_raises(self):
        for bad in ["2026-02-30", "2026/01/01", "26-01-01", "", "2026-1-1", "2026-01-01\n"]:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    iso_week_number(bad)
        for bad in [None, 20260101, ["2026-01-01"]]:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    iso_week_number(bad)
        # 年が 0 の日付は存在しないので ValueError
        with self.assertRaises(ValueError):
            iso_week_number("0000-01-01")

    # 結果は整数で、表示は「週」を付けた文字列になる
    def test_result_type_and_display(self):
        week = iso_week_number("2026-12-17")
        self.assertIsInstance(week, int)
        self.assertEqual(format_week(week), "51週")
        # 表示用の関数も整数以外を拒否する
        with self.assertRaises(ValueError):
            format_week(5.0)


if __name__ == "__main__":
    unittest.main()
