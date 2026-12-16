#!/usr/bin/env python3
# ledger_month.monthly_totals の試験。月ごとの入金と出金の分け方と、不正な入力の ValueError を確かめる。
import unittest

from ledger_month import monthly_totals


class MonthlyTotalsTest(unittest.TestCase):
    # {"責務":{"MonthlyTotalsTest":"monthly_totals の月別集計と不正入力の扱いを試験する"},"フィールド":{}}

    def test_月ごとの入金と出金を分けて返す(self):
        entries = [
            {"date": "2026-02-10", "kind": "入金", "amount": 1000},
            {"date": "2026-01-25", "kind": "出金", "amount": 300},
            {"date": "2026-01-03", "kind": "入金", "amount": 500},
            {"date": "2026-01-20", "kind": "入金", "amount": 200},
        ]
        result = monthly_totals(entries)
        # 年月の昇順に並び、入金と出金が分かれて合計される
        self.assertEqual(
            result,
            {
                "2026-01": {"入金": 700, "出金": 300},
                "2026-02": {"入金": 1000, "出金": 0},
            },
        )
        self.assertEqual(list(result), ["2026-01", "2026-02"])

    def test_空の一覧は空の辞書を返す(self):
        self.assertEqual(monthly_totals([]), {})

    def test_不正な件はValueError(self):
        # 日付の形式が違う
        with self.assertRaises(ValueError):
            monthly_totals([{"date": "2026/01/03", "kind": "入金", "amount": 1}])
        # 存在しない日付
        with self.assertRaises(ValueError):
            monthly_totals([{"date": "2026-02-30", "kind": "入金", "amount": 1}])
        # 種類が違う
        with self.assertRaises(ValueError):
            monthly_totals([{"date": "2026-01-03", "kind": "振替", "amount": 1}])
        # 金額が負
        with self.assertRaises(ValueError):
            monthly_totals([{"date": "2026-01-03", "kind": "出金", "amount": -1}])
        # 一覧が list でない
        with self.assertRaises(ValueError):
            monthly_totals("入出金")


if __name__ == "__main__":
    unittest.main()
