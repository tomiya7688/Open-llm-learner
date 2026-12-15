#!/usr/bin/env python3
# 期間の日数と年月の差（U3604）の試験: 日付の検査、日数、年月日の差（月末の扱い・うるう年）、和暦の表示文、範囲外の拒否。
# {"責務":{"PeriodSpanTest":"期間の日数・年月日の差・和暦付きの表示文が仕様どおりであり、不正な入力を拒否することを確かめる"},
#  "処理":["ISO の日付の受理と拒否を確かめる","日数と年月日の差を確かめる（うるう年と月末を含む）","表示文と和暦の表記を確かめる","終了日が前、明治より前、未来の時に拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import period_span  # noqa: E402


class PeriodSpanTest(unittest.TestCase):
    # {"責務":{"test_parse_iso_date":"YYYY-MM-DD の受理と、形式違い・存在しない日付の拒否を確かめる"},"処理":["正しい形式を date にできることを確かめる","区切りの違い・桁の違い・非文字列・存在しない日付を ValueError にすることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_parse_iso_date(self):
        self.assertEqual(period_span.parse_iso_date("2024-02-29"), datetime.date(2024, 2, 29))
        for bad in ["2024/02/29", "2024-2-9", "20240229", "2023-02-29", "2024-13-01", "", None, 20240229]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    period_span.parse_iso_date(bad)

    # {"責務":{"test_days":"日数が終了日から開始日を引いた差であり、同じ日は 0 日になることを確かめる"},"処理":["同日の時は 0 日を確かめる","うるう年をまたぐ日数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_days(self):
        same = period_span.describe_period("2024-01-05", "2024-01-05")
        self.assertEqual(same["days"], 0)
        # 2024 年は閏年なので 2 月は 29 日まである。2024-01-01 から 2025-01-01 までは 366 日。
        leap = period_span.describe_period("2024-01-01", "2025-01-01")
        self.assertEqual(leap["days"], 366)
        self.assertEqual((leap["years"], leap["months"], leap["remainder_days"]), (1, 0, 0))

    # {"責務":{"test_calendar_span":"年月日の差が暦どおりであり、月末の扱いが仕様どおりであることを確かめる"},"処理":["通常の月またぎの差を確かめる","閏年の 2 月末をまたぐ差を確かめる","大の月から小の月へ移る月末の丸めを確かめる","1 年を超える差を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_calendar_span(self):
        d = datetime.date
        # 1 月 5 日から 3 月 1 日（2024 年は閏年）は 1 か月と 25 日。
        self.assertEqual(period_span.calendar_span(d(2024, 1, 5), d(2024, 3, 1)), (0, 1, 25))
        # 1 月 31 日から 2 月 29 日は、末日への丸めにより 1 か月と 0 日。
        self.assertEqual(period_span.calendar_span(d(2024, 1, 31), d(2024, 2, 29)), (0, 1, 0))
        # 1 月 31 日から 3 月 1 日は、2 月末に丸めた日から 1 日。
        self.assertEqual(period_span.calendar_span(d(2023, 1, 31), d(2023, 3, 1)), (0, 1, 1))
        # 2019 年 3 月 15 日から 2024 年 4 月 14 日は 5 年 0 か月 30 日。
        self.assertEqual(period_span.calendar_span(d(2019, 3, 15), d(2024, 4, 14)), (5, 0, 30))
        self.assertEqual(period_span.calendar_span(d(2020, 6, 1), d(2020, 6, 1)), (0, 0, 0))

    # {"責務":{"test_text_and_wareki":"表示文と開始日・終了日の和暦の表記が仕様どおりであることを確かめる"},"処理":["平成と令和をまたぐ期間の表示文を確かめる","各項目の値が表示文の数字と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_text_and_wareki(self):
        result = period_span.describe_period("2024-01-05", "2024-03-01")
        self.assertEqual(result["start_wareki"], "令和6年1月5日")
        self.assertEqual(result["end_wareki"], "令和6年3月1日")
        self.assertEqual(result["text"], "令和6年1月5日から令和6年3月1日まで 56日（0年1か月25日）")
        self.assertEqual(
            (result["days"], result["years"], result["months"], result["remainder_days"]),
            (56, 0, 1, 25),
        )
        # 平成の最後の日から令和の初日まで。
        heisei = period_span.describe_period("1989-01-08", "2019-05-01")
        self.assertEqual(heisei["start_wareki"], "平成元年1月8日")
        self.assertEqual(heisei["end_wareki"], "令和元年5月1日")

    # {"責務":{"test_reject_invalid_range":"終了日が前の時と、明治より前・未来の日付の時に拒否することを確かめる"},"処理":["終了日が開始日より前の時の ValueError を確かめる","明治より前の日付の ValueError を確かめる","未来の日付の ValueError を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_invalid_range(self):
        with self.assertRaises(ValueError):
            period_span.describe_period("2024-03-01", "2024-01-05")
        with self.assertRaises(ValueError):
            period_span.describe_period("1868-10-22", "1868-10-30")
        future = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError):
            period_span.describe_period("2024-01-01", future)


if __name__ == "__main__":
    unittest.main()
