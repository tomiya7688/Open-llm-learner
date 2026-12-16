#!/usr/bin/env python3
# 道具の貸出と返却期限の試験: 期限を過ぎた貸出だけを返すこと、期限当日の扱い、不正な入力の例外。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loan_return  # noqa: E402


class LoanReturnTest(unittest.TestCase):
    # {"責務":{"LoanReturnTest":"道具の貸出と返却期限の試験"},"処理":["期限切れの抽出と並びを確かめる","不正な入力が例外になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_期限を過ぎた貸出だけを返す(self):
        # {"責務":{"test_期限を過ぎた貸出だけを返す":"期限内・期限当日・期限切れの貸出を分け、期限切れだけが期限日の順に返ることを確かめる"},"処理":["期限当日は含まれないことを確かめる","期限切れの日数を確かめる","期限日の順に並ぶことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        loans = [
            ("はしご", "2026-01-10", 7),   # 期限 01-17
            ("脚立", "2026-01-01", 10),    # 期限 01-11
            ("ドリル", "2026-01-05", 6),   # 期限 01-11
            ("のこぎり", "2026-01-20", 3),  # 期限 01-23
        ]
        result = loan_return.overdue_loans(loans, "2026-01-17")
        # 期限当日の はしご は除く。期限切れは 01-11 の二件（品名順）
        self.assertEqual(result, [("ドリル", "2026-01-11", 6), ("脚立", "2026-01-11", 6)])
        # 入力の列は変わらない
        self.assertEqual(len(loans), 4)

    def test_不正な入力は例外にする(self):
        # {"責務":{"test_不正な入力は例外にする":"日付の形式・期限の日数・基準の日付の不正が ValueError になることを確かめる"},"処理":["日付の形式が不正な入力を試す","存在しない日付を試す","期限の日数が負・bool の入力を試す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            loan_return.overdue_loans([("a", "2026/01/01", 3)], "2026-01-10")
        with self.assertRaises(ValueError):
            loan_return.overdue_loans([("a", "2026-02-30", 3)], "2026-01-10")
        with self.assertRaises(ValueError):
            loan_return.overdue_loans([("a", "2026-01-01", -1)], "2026-01-10")
        with self.assertRaises(ValueError):
            loan_return.overdue_loans([("a", "2026-01-01", True)], "2026-01-10")
        with self.assertRaises(ValueError):
            loan_return.overdue_loans([("a", "2026-01-01", 3)], "bad")


if __name__ == "__main__":
    unittest.main()
