#!/usr/bin/env python3
# ごみの収集日（garbage_schedule）の試験: 曜日の一致・期間の両端・不正な日付・曜日・期間の拒否。
# {"責務":{"GarbageScheduleTest":"garbage_schedule の収集日が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["曜日一致と期間の両端を確かめる","不正な日付・曜日・期間を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import garbage_schedule  # noqa: E402


class GarbageScheduleTest(unittest.TestCase):
    # {"責務":{"GarbageScheduleTest":"ごみの収集日の試験"},"処理":["収集日の計算と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_weekly_dates_inclusive(self):
        # {"責務":{"test_weekly_dates_inclusive":"開始日と終了日を含み、指定の曜日だけ並ぶことを確かめる"},"処理":["2026-12-14（月）から 2 週間の火曜と金曜を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        # 2026-12-14 は月曜日
        result = garbage_schedule.collection_dates("2026-12-14", [1, 4], "2026-12-27")
        self.assertEqual(result, ["2026-12-15", "2026-12-18", "2026-12-22", "2026-12-25"])

    def test_single_day_range(self):
        # {"責務":{"test_single_day_range":"開始日と終了日が同じ日の場合を確かめる"},"処理":["該当する曜日なら 1 件、違えば 0 件になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(garbage_schedule.collection_dates("2026-12-15", [1], "2026-12-15"), ["2026-12-15"])
        self.assertEqual(garbage_schedule.collection_dates("2026-12-15", [0], "2026-12-15"), [])

    def test_max_span_allowed(self):
        # {"責務":{"test_max_span_allowed":"差がちょうど 366 日の期間が受け付けられることを確かめる"},"処理":["2026-01-01 から 366 日後までの全曜日を指定し、件数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        result = garbage_schedule.collection_dates("2026-01-01", list(range(7)), "2027-01-02")
        self.assertEqual(len(result), 367)

    def test_invalid_dates_raise(self):
        # {"責務":{"test_invalid_dates_raise":"形式違い・存在しない日付・型違いが ValueError になることを確かめる"},"処理":["不正な開始日と終了日を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_dates = ["2026/12/15", "20261215", "2026-02-30", "2026-13-01", "", None, 20261215]
        for bad in bad_dates:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    garbage_schedule.collection_dates(bad, [0], "2026-12-31")
                with self.assertRaises(ValueError):
                    garbage_schedule.collection_dates("2026-12-01", [0], bad)

    def test_invalid_weekdays_raise(self):
        # {"責務":{"test_invalid_weekdays_raise":"空・範囲外・重複・bool・非整数の曜日が ValueError になることを確かめる"},"処理":["不正な曜日の一覧を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_lists = [[], [7], [-1], [1, 1], [True], ["1"], [1.0]]
        for bad in bad_lists:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    garbage_schedule.collection_dates("2026-12-01", bad, "2026-12-31")

    def test_reversed_or_too_long_range_raises(self):
        # {"責務":{"test_reversed_or_too_long_range_raises":"終了日が開始日より前、または差が 366 日を超える場合に ValueError になることを確かめる"},"処理":["逆順の期間と 367 日の期間を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            garbage_schedule.collection_dates("2026-12-15", [0], "2026-12-14")
        with self.assertRaises(ValueError):
            garbage_schedule.collection_dates("2026-01-01", [0], "2027-01-03")


if __name__ == "__main__":
    unittest.main()
