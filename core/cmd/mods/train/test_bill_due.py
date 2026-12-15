#!/usr/bin/env python3
# 支払い期限の分類（bill_due）の試験: 期限切れ・今週・来月・それ以降の境目と、不正な入力の拒否。
# {"責務":{"BillDueTest":"bill_due の分類が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["各分類の境目を確かめる","年をまたぐ来月の判定を確かめる","不正な項目と日付を拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bill_due  # noqa: E402


class BillDueTest(unittest.TestCase):
    # {"責務":{"BillDueTest":"支払い期限の分類の試験"},"処理":["分類と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_categories(self):
        # {"責務":{"test_categories":"4 つの分類に正しく入り、期限順に並ぶことを確かめる"},"処理":["今日が 2026-12-15 の場合の各項目を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        items = [
            {"name": "gas", "due": "2026-12-20"},
            {"name": "water", "due": "2026-12-10"},
            {"name": "phone", "due": "2026-12-15"},
            {"name": "rent", "due": "2027-01-05"},
            {"name": "tax", "due": "2027-03-01"},
            {"name": "card", "due": "2026-12-22"},
        ]
        result = bill_due.due_summary(items, "2026-12-15")
        self.assertEqual(result["overdue"], ["water"])
        self.assertEqual(result["this_week"], ["phone", "gas"])
        self.assertEqual(result["next_month"], ["rent"])
        self.assertEqual(result["later"], ["card", "tax"])

    def test_week_boundary_and_year_wrap(self):
        # {"責務":{"test_week_boundary_and_year_wrap":"今週の終わり（今日から 7 日間）と 12 月からの翌年 1 月の判定を確かめる"},"処理":["今日の 6 日後は今週、7 日後は来月以外のため later になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        items = [
            {"name": "last_day", "due": "2026-12-21"},
            {"name": "after_week", "due": "2026-12-22"},
            {"name": "jan", "due": "2027-01-31"},
        ]
        result = bill_due.due_summary(items, "2026-12-15")
        self.assertEqual(result["this_week"], ["last_day"])
        self.assertEqual(result["later"], ["after_week"])
        self.assertEqual(result["next_month"], ["jan"])

    def test_names_sorted_by_due_then_name(self):
        # {"責務":{"test_names_sorted_by_due_then_name":"同じ期限の項目が名前順に並ぶことを確かめる"},"処理":["同じ日付の 2 件を並べて確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        items = [{"name": "b", "due": "2026-12-16"}, {"name": "a", "due": "2026-12-16"}]
        result = bill_due.due_summary(items, "2026-12-15")
        self.assertEqual(result["this_week"], ["a", "b"])

    def test_empty_items(self):
        # {"責務":{"test_empty_items":"項目が空の場合に全分類が空になることを確かめる"},"処理":["空の list を渡して確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(
            bill_due.due_summary([], "2026-12-15"),
            {"overdue": [], "this_week": [], "next_month": [], "later": []},
        )

    def test_missing_key_raises(self):
        # {"責務":{"test_missing_key_raises":"name または due が無い項目が ValueError になることを確かめる"},"処理":["due の無い項目と name の無い項目を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            bill_due.due_summary([{"name": "x"}], "2026-12-15")
        with self.assertRaises(ValueError):
            bill_due.due_summary([{"due": "2026-12-15"}], "2026-12-15")

    def test_invalid_date_raises(self):
        # {"責務":{"test_invalid_date_raises":"存在しない日付・形式違いの期限と今日が ValueError になることを確かめる"},"処理":["不正な期限と今日を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            bill_due.due_summary([{"name": "x", "due": "2026-02-30"}], "2026-12-15")
        with self.assertRaises(ValueError):
            bill_due.due_summary([{"name": "x", "due": "2026/12/20"}], "2026-12-15")
        with self.assertRaises(ValueError):
            bill_due.due_summary([], "2026-13-01")

    def test_duplicate_name_raises(self):
        # {"責務":{"test_duplicate_name_raises":"同じ名前の項目が ValueError になることを確かめる"},"処理":["同名の 2 件を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        items = [{"name": "gas", "due": "2026-12-20"}, {"name": "gas", "due": "2026-12-25"}]
        with self.assertRaises(ValueError):
            bill_due.due_summary(items, "2026-12-15")


if __name__ == "__main__":
    unittest.main()
