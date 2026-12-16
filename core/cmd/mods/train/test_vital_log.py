"""vital_log の試験（U4202）。"""

import unittest

from vital_log import vital_summary


class VitalLogTest(unittest.TestCase):
    # 試験: 平均・最高・最低を小数第一位で返す
    def test_平均・最高・最低を小数第一位で返す(self):
        rows = [
            {"date": "2026-12-14", "item": "血圧", "value": 120},
            {"date": "2026-12-15", "item": "血圧", "value": 125},
            {"date": "2026-12-16", "item": "血圧", "value": 128},
            {"date": "2026-12-16", "item": "体温", "value": 36.5},
        ]
        result = vital_summary(rows)
        # 血圧の平均は 373 / 3 = 124.33… → 124.3
        self.assertEqual(result["血圧"], {"mean": 124.3, "max": 128.0, "min": 120.0})
        self.assertEqual(result["体温"], {"mean": 36.5, "max": 36.5, "min": 36.5})
        # 項目名の昇順に並ぶ
        self.assertEqual(list(result), ["体温", "血圧"])

    # 試験: 空の記録は空の辞書を返す
    def test_空の記録は空の辞書(self):
        self.assertEqual(vital_summary([]), {})

    # 試験: 日付が不正なら ValueError
    def test_日付が不正ならValueError(self):
        with self.assertRaises(ValueError):
            vital_summary([{"date": "2026-13-01", "item": "体温", "value": 36.0}])

    # 試験: 数値でない値・bool・無限大は ValueError
    def test_数値が不正ならValueError(self):
        with self.assertRaises(ValueError):
            vital_summary([{"date": "2026-12-16", "item": "体温", "value": "36.5"}])
        with self.assertRaises(ValueError):
            vital_summary([{"date": "2026-12-16", "item": "体温", "value": True}])
        with self.assertRaises(ValueError):
            vital_summary([{"date": "2026-12-16", "item": "体温", "value": float("inf")}])


if __name__ == "__main__":
    unittest.main()
