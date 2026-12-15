#!/usr/bin/env python3
# 貸し出し品の返却予定日（rental_due）の試験: 日数の加算・期限切れの判定・並び・不正な入力の拒否。
# {"責務":{"RentalDueTest":"rental_due の返却予定日と期限切れ判定が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["返却予定日の加算と年またぎを確かめる","期限切れの判定と並びを確かめる","不正な日数・日付・項目を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rental_due  # noqa: E402


class RentalDueTest(unittest.TestCase):
    # {"責務":{"RentalDueTest":"貸し出し品の返却予定日の試験"},"処理":["返却予定日・期限切れ・拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_due_date_simple_and_year_wrap(self):
        # {"責務":{"test_due_date_simple_and_year_wrap":"日数の加算と年をまたぐ計算が正しいことを確かめる"},"処理":["通常の加算と 12 月末からの加算を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(rental_due.due_date("2026-12-01", 14), "2026-12-15")
        self.assertEqual(rental_due.due_date("2026-12-25", 10), "2027-01-04")
        self.assertEqual(rental_due.due_date("2028-02-20", 9), "2028-02-29")

    def test_overdue_sorted_and_filtered(self):
        # {"責務":{"test_overdue_sorted_and_filtered":"期限切れの品だけが返却予定日の早い順に並ぶことを確かめる"},"処理":["今日より前に期限が来る品と来ない品を混ぜて確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        loans = [
            {"item": "drill", "lent_on": "2026-12-01", "days": 7},
            {"item": "ladder", "lent_on": "2026-11-20", "days": 10},
            {"item": "saw", "lent_on": "2026-12-10", "days": 14},
            {"item": "bike", "lent_on": "2026-12-01", "days": 14},
        ]
        result = rental_due.overdue(loans, "2026-12-15")
        self.assertEqual(
            result,
            [
                {"item": "ladder", "due": "2026-11-30"},
                {"item": "drill", "due": "2026-12-08"},
            ],
        )

    def test_due_day_is_not_overdue(self):
        # {"責務":{"test_due_day_is_not_overdue":"返却予定日当日は期限切れに入らないことを確かめる"},"処理":["due が今日と同じ品の扱いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        loans = [{"item": "tent", "lent_on": "2026-12-01", "days": 14}]
        self.assertEqual(rental_due.overdue(loans, "2026-12-15"), [])
        self.assertEqual(rental_due.overdue(loans, "2026-12-16")[0]["item"], "tent")

    def test_invalid_days_raise(self):
        # {"責務":{"test_invalid_days_raise":"0・負の数・bool・非整数の日数が ValueError になることを確かめる"},"処理":["不正な日数を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (0, -3, True, False, 1.5, "7", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    rental_due.due_date("2026-12-01", bad)
                with self.assertRaises(ValueError):
                    rental_due.overdue([{"item": "x", "lent_on": "2026-12-01", "days": bad}], "2026-12-15")

    def test_invalid_dates_raise(self):
        # {"責務":{"test_invalid_dates_raise":"存在しない日付・形式違いの貸出日と今日が ValueError になることを確かめる"},"処理":["不正な日付を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            rental_due.due_date("2026-02-29", 7)
        with self.assertRaises(ValueError):
            rental_due.due_date("2026/12/01", 7)
        with self.assertRaises(ValueError):
            rental_due.overdue([], "2026-12-32")

    def test_invalid_loan_item_raises(self):
        # {"責務":{"test_invalid_loan_item_raises":"項目の欠落・空の品名が ValueError になることを確かめる"},"処理":["欠けた項目と空の品名を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            rental_due.overdue([{"item": "x", "lent_on": "2026-12-01"}], "2026-12-15")
        with self.assertRaises(ValueError):
            rental_due.overdue([{"item": " ", "lent_on": "2026-12-01", "days": 3}], "2026-12-15")


if __name__ == "__main__":
    unittest.main()
