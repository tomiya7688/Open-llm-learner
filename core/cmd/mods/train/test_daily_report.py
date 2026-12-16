#!/usr/bin/env python3
# 作業日報の日ごとの合計の試験: 日付ごとの合計と日付順、不正な入力の拒否を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import daily_report  # noqa: E402


class DailyReportTest(unittest.TestCase):
    # {"責務":{"DailyReportTest":"daily_totals の振る舞いを確かめる"},"処理":["日付ごとの合計と日付順を確かめる","不正な入力が ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_daily_totals_sorted_by_date(self):
        # {"責務":{"test_daily_totals_sorted_by_date":"日付ごとの時間を合計し、日付順に返すことを確かめる"},"処理":["同じ日付の行を足す","日付の昇順で返ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [("2026-05-02", 1.5), ("2026-05-01", 2), ("2026-05-02", 2.5), ("2026-05-01", 0.5)]
        self.assertEqual(
            daily_report.daily_totals(rows),
            [("2026-05-01", 2.5), ("2026-05-02", 4.0)],
        )

    def test_empty_rows_return_empty(self):
        # {"責務":{"test_empty_rows_return_empty":"行が無いときは空の一覧を返すことを確かめる"},"処理":["空の列を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(daily_report.daily_totals([]), [])

    def test_input_is_not_modified(self):
        # {"責務":{"test_input_is_not_modified":"入力の列が変更されないことを確かめる"},"処理":["入力を複製して渡す","呼出し後に比べる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [("2026-05-01", 1), ("2026-05-01", 2)]
        before = list(rows)
        daily_report.daily_totals(rows)
        self.assertEqual(rows, before)

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な日付・時間・行の形が ValueError になることを確かめる"},"処理":["日付の形式違い・存在しない日付を拒否する","負・NaN・bool・文字列の時間を拒否する","行の形が違うものを拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_rows = [
            [("2026/05/01", 1)],
            [("2026-02-30", 1)],
            [(None, 1)],
            [("2026-05-01", -1)],
            [("2026-05-01", float("nan"))],
            [("2026-05-01", True)],
            [("2026-05-01", "2")],
            [("2026-05-01",)],
            ["2026-05-01"],
        ]
        for rows in bad_rows:
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    daily_report.daily_totals(rows)


if __name__ == "__main__":
    unittest.main()
