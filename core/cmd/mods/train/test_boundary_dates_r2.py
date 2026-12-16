# V4128 日付系（締め切り・和暦・返却期限）の月末・閏年・不正な日付の試験。外部通信はしない。
import unittest

import deadline_days as dd
import rental_due as rd
import wareki as wr


# {"責務":{"DatesBoundaryTest":"締め切り・和暦・返却期限の関数が月末・閏年・不正な日付を正しく扱うことを確かめる"}}
class DatesBoundaryTest(unittest.TestCase):
    # {"責務":{"test_deadline_month_end_crossing":"月末をまたぐ締め切りの暦日数と営業日数を確かめる"},
    #  "処理":["2026-01-30（金）から 2026-02-02（月）まで、暦日 3・営業日 1（土日を除く）を確かめる"],"引数":{},"戻り値":[]}
    def test_deadline_month_end_crossing(self):
        got = dd.deadline_counts("2026-01-30", "2026-02-02", [])
        self.assertEqual(got, {"calendar_days": 3, "business_days": 1})

    # {"責務":{"test_deadline_leap_day_counted":"閏年の 2 月 29 日を数えること、平年では存在しないことを確かめる"},
    #  "処理":["2028（閏年）の 2 月 28 日から 3 月 1 日までは暦日 2、2027（平年）は暦日 1 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_deadline_leap_day_counted(self):
        leap = dd.deadline_counts("2028-02-28", "2028-03-01", [])
        self.assertEqual(leap, {"calendar_days": 2, "business_days": 2})
        common = dd.deadline_counts("2027-02-28", "2027-03-01", [])
        self.assertEqual(common, {"calendar_days": 1, "business_days": 1})

    # {"責務":{"test_deadline_invalid_dates_rejected":"存在しない日付・形の違う日付・月日の範囲外を ValueError で拒否することを確かめる"},
    #  "処理":["2026-02-29（平年）、2026-04-31、2026-13-01、2026/12/15、20261215 を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_deadline_invalid_dates_rejected(self):
        for bad in ("2026-02-29", "2026-04-31", "2026-13-01", "2026/12/15", "20261215"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    dd.deadline_counts(bad, "2026-12-31", [])
                with self.assertRaises(ValueError):
                    dd.deadline_counts("2026-12-16", bad, [])

    # {"責務":{"test_deadline_holiday_out_of_range_rejected":"休日の列が不正（文字列・存在しない日付）な時は ValueError になることを確かめる"},
    #  "処理":["休日を文字列で渡す場合と、存在しない日付を含む列を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_deadline_holiday_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            dd.deadline_counts("2026-12-16", "2026-12-18", "2026-12-17")
        with self.assertRaises(ValueError):
            dd.deadline_counts("2026-12-16", "2026-12-18", ["2026-12-32"])

    # {"責務":{"test_deadline_past_is_negative":"締め切りが今日より前の時、両方の数が負になることを確かめる"},
    #  "処理":["2026-12-16（水）から 2026-12-14（月）まで、暦日 -2・営業日 -2 を確かめる"],"引数":{},"戻り値":[]}
    def test_deadline_past_is_negative(self):
        got = dd.deadline_counts("2026-12-16", "2026-12-14", [])
        self.assertEqual(got, {"calendar_days": -2, "business_days": -2})

    # {"責務":{"test_wareki_era_switch_days":"元号の切り替わりの日（令和元年・平成 31 年の最終日）を正しく和暦にすることを確かめる"},
    #  "処理":["2019-04-30 は平成31年、2019-05-01 は令和元年になることを確かめる"],"引数":{},"戻り値":[]}
    def test_wareki_era_switch_days(self):
        self.assertEqual(wr.to_wareki(2019, 4, 30), "平成31年4月30日")
        self.assertEqual(wr.to_wareki(2019, 5, 1), "令和元年5月1日")

    # {"責務":{"test_wareki_leap_day":"閏年の 2 月 29 日は和暦にでき、平年の 2 月 29 日は ValueError になることを確かめる"},
    #  "処理":["2000-02-29 は平成12年2月29日、2019-02-29 は ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_wareki_leap_day(self):
        self.assertEqual(wr.to_wareki(2000, 2, 29), "平成12年2月29日")
        with self.assertRaises(ValueError):
            wr.to_wareki(2019, 2, 29)

    # {"責務":{"test_from_wareki_era_boundary":"元号の期間の最初と最後の日を西暦にでき、期間の外は ValueError になることを確かめる"},
    #  "処理":["昭和64年1月7日は1989-01-07、昭和64年1月8日（平成の初日）は ValueError、令和元年4月30日は ValueError を確かめる"],"引数":{},"戻り値":[]}
    def test_from_wareki_era_boundary(self):
        self.assertEqual(wr.from_wareki("昭和", 64, 1, 7), (1989, 1, 7))
        with self.assertRaises(ValueError):
            wr.from_wareki("昭和", 64, 1, 8)
        with self.assertRaises(ValueError):
            wr.from_wareki("令和", 1, 4, 30)
        self.assertEqual(wr.from_wareki("令和", 1, 5, 1), (2019, 5, 1))

    # {"責務":{"test_from_wareki_leap_day":"令和 2 年（閏年）の 2 月 29 日は変換でき、平成 31 年の 2 月 29 日は ValueError になることを確かめる"},
    #  "処理":["令和2年2月29日は2020-02-29、平成31年2月29日は ValueError を確かめる"],"引数":{},"戻り値":[]}
    def test_from_wareki_leap_day(self):
        self.assertEqual(wr.from_wareki("令和", 2, 2, 29), (2020, 2, 29))
        with self.assertRaises(ValueError):
            wr.from_wareki("平成", 31, 2, 29)

    # {"責務":{"test_rental_due_month_and_leap_end":"貸出日が月末・閏年の 2 月末をまたぐ返却予定日を確かめる"},
    #  "処理":["2024-02-28 の 1 日後は 2024-02-29、2023-02-28 の 1 日後は 2023-03-01、2024-01-31 の 30 日後は 2024-03-01 を確かめる"],"引数":{},"戻り値":[]}
    def test_rental_due_month_and_leap_end(self):
        self.assertEqual(rd.due_date("2024-02-28", 1), "2024-02-29")
        self.assertEqual(rd.due_date("2023-02-28", 1), "2023-03-01")
        self.assertEqual(rd.due_date("2024-01-31", 30), "2024-03-01")
        self.assertEqual(rd.due_date("2024-12-31", 1), "2025-01-01")

    # {"責務":{"test_rental_due_invalid_rejected":"存在しない貸出日・0 日・負の日数・bool の日数を ValueError で拒否することを確かめる"},
    #  "処理":["2023-02-29、0 日、-1 日、True の日数を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_rental_due_invalid_rejected(self):
        with self.assertRaises(ValueError):
            rd.due_date("2023-02-29", 7)
        with self.assertRaises(ValueError):
            rd.due_date("2024-02-29", 0)
        with self.assertRaises(ValueError):
            rd.due_date("2024-02-29", -1)
        with self.assertRaises(ValueError):
            rd.due_date("2024-02-29", True)

    # {"責務":{"test_overdue_due_day_is_not_overdue":"返却予定日が今日ちょうどの品は返却期限切れに入らず、翌日は入ることを確かめる"},
    #  "処理":["2024-02-01 の 29 日貸しは 2024-03-01 が期限、今日が期限日の時は含まず、翌日は含むことを確かめる"],"引数":{},"戻り値":[]}
    def test_overdue_due_day_is_not_overdue(self):
        loan = [{"item": "本", "lent_on": "2024-02-01", "days": 29}]
        self.assertEqual(rd.overdue(loan, "2024-03-01"), [])
        self.assertEqual(rd.overdue(loan, "2024-03-02"), [{"item": "本", "due": "2024-03-01"}])


if __name__ == "__main__":
    unittest.main()
