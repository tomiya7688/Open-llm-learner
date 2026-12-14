# 保守作業の期限管理（maintenance_tools）の試験（U2306）。
# {"責務":{"module":"次回期限の計算、残り日数、超過・間近・余裕の分類、表示文字列、入力の誤りを ValueError で弾くことを確かめる"}}
import unittest

import maintenance_tools as mt


# {"責務":{"MaintenanceToolsTest":"next_due・days_left・check_schedule の試験"}}
class MaintenanceToolsTest(unittest.TestCase):
    # {"責務":{"test_next_due_adds_interval":"最終実施日に周期日数を加えた期限日を返すことを確かめる"}}
    def test_next_due_adds_interval(self):
        self.assertEqual(mt.next_due("2026-01-10", 30), "2026-02-09")

    # {"責務":{"test_next_due_crosses_year":"年をまたぐ周期でも正しい期限日になることを確かめる"}}
    def test_next_due_crosses_year(self):
        self.assertEqual(mt.next_due("2026-12-20", 15), "2027-01-04")

    # {"責務":{"test_next_due_leap_day":"うるう年の 2 月 29 日を正しく扱うことを確かめる"}}
    def test_next_due_leap_day(self):
        self.assertEqual(mt.next_due("2028-02-28", 1), "2028-02-29")

    # {"責務":{"test_days_left_signs":"残り日数が未来は正、当日は 0、過去は負になることを確かめる"}}
    def test_days_left_signs(self):
        self.assertEqual(mt.days_left("2026-12-14", "2026-12-21"), 7)
        self.assertEqual(mt.days_left("2026-12-14", "2026-12-14"), 0)
        self.assertEqual(mt.days_left("2026-12-14", "2026-12-10"), -4)

    # {"責務":{"test_check_schedule_classifies":"超過・7日以内・余裕の境界値が正しく分類されることを確かめる"}}
    def test_check_schedule_classifies(self):
        items = [
            {"name": "超過", "last_done": "2026-11-01", "interval_days": 10},   # 期限 11/11 は超過
            {"name": "当日", "last_done": "2026-11-14", "interval_days": 30},   # 期限 12/14 は当日
            {"name": "七日", "last_done": "2026-12-01", "interval_days": 20},   # 期限 12/21 は 7 日後
            {"name": "余裕", "last_done": "2026-12-01", "interval_days": 30},   # 期限 12/31 は 17 日後
        ]
        result = mt.check_schedule(items, "2026-12-14")
        self.assertEqual([e["name"] for e in result["overdue"]], ["超過"])
        self.assertEqual([e["name"] for e in result["soon"]], ["当日", "七日"])
        self.assertEqual([e["name"] for e in result["ok"]], ["余裕"])
        self.assertEqual(result["soon"][0]["days_left"], 0)
        self.assertEqual(result["soon"][1]["due"], "2026-12-21")

    # {"責務":{"test_check_schedule_display":"表示文字列に基準日と各区分の件数、項目名が含まれることを確かめる"}}
    def test_check_schedule_display(self):
        items = [{"name": "フィルタ清掃", "last_done": "2026-11-01", "interval_days": 10}]
        text = mt.check_schedule(items, "2026-12-14")["display"]
        self.assertIn("基準日 2026-12-14", text)
        self.assertIn("超過: 1 件", text)
        self.assertIn("フィルタ清掃", text)
        self.assertIn("日超過", text)

    # {"責務":{"test_invalid_date_format_raises":"日付形式の誤りや実在しない日付が ValueError になることを確かめる"}}
    def test_invalid_date_format_raises(self):
        with self.assertRaises(ValueError):
            mt.next_due("2026/01/10", 5)
        with self.assertRaises(ValueError):
            mt.next_due("2026-1-5", 5)
        with self.assertRaises(ValueError):
            mt.days_left("2026-02-30", "2026-03-01")
        with self.assertRaises(ValueError):
            mt.days_left("2026-12-14", None)

    # {"責務":{"test_interval_below_one_raises":"周期が 0 以下、整数でない、真偽値の場合に ValueError になることを確かめる"}}
    def test_interval_below_one_raises(self):
        for bad in (0, -3, 1.5, "7", True):
            with self.subTest(interval=bad):
                with self.assertRaises(ValueError):
                    mt.next_due("2026-01-01", bad)

    # {"責務":{"test_empty_items_raises":"空のリストや list でない値が ValueError になることを確かめる"}}
    def test_empty_items_raises(self):
        with self.assertRaises(ValueError):
            mt.check_schedule([], "2026-12-14")
        with self.assertRaises(ValueError):
            mt.check_schedule(None, "2026-12-14")

    # {"責務":{"test_item_missing_key_raises":"項目のキー不足・空の名前・不正な項目の型が ValueError になることを確かめる"}}
    def test_item_missing_key_raises(self):
        with self.assertRaises(ValueError):
            mt.check_schedule([{"name": "A", "last_done": "2026-01-01"}], "2026-12-14")
        with self.assertRaises(ValueError):
            mt.check_schedule([{"name": " ", "last_done": "2026-01-01", "interval_days": 3}], "2026-12-14")
        with self.assertRaises(ValueError):
            mt.check_schedule(["not a dict"], "2026-12-14")

    # {"責務":{"test_check_schedule_invalid_today_raises":"基準日の形式が誤っている場合に ValueError になることを確かめる"}}
    def test_check_schedule_invalid_today_raises(self):
        items = [{"name": "A", "last_done": "2026-01-01", "interval_days": 3}]
        with self.assertRaises(ValueError):
            mt.check_schedule(items, "12/14/2026")


if __name__ == "__main__":
    unittest.main()
