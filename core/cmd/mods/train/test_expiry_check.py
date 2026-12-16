"""expiry_check の試験。"""

import unittest

from expiry_check import expiring_items

_ITEMS = [
    ("牛乳", "2027-01-09"),    # 今日の 1 日前 → 期限切れ
    ("豆腐", "2027-01-15"),    # 今日の 5 日後 → 期限が近い（within_days=7）
    ("ヨーグルト", "2027-01-20"),  # 今日の 10 日後 → どちらにも入らない
    ("卵", "2027-01-12"),      # 今日の 2 日後 → 期限が近い
    ("缶詰", "2027-01-05"),    # 今日より前 → 期限切れ
]


class TestExpiryCheck(unittest.TestCase):
    # 期限切れと期限が近いものを分けて返す
    def test_期限切れと期限が近いものを分けて返す(self):
        result = expiring_items(_ITEMS, "2027-01-10", 7)
        # 期限切れは期限の早い順
        self.assertEqual(
            result["expired"],
            [("缶詰", "2027-01-05", -5), ("牛乳", "2027-01-09", -1)],
        )
        # 期限が近いのは期限の早い順
        self.assertEqual(result["soon"], [("卵", "2027-01-12", 2), ("豆腐", "2027-01-15", 5)])

    # 今日が期限の日は期限切れではなく、期限が近いに入る
    def test_今日が期限の日は期限が近いに入る(self):
        result = expiring_items([("パン", "2027-01-10")], "2027-01-10", 0)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["soon"], [("パン", "2027-01-10", 0)])

    # 空の一覧は両方とも空になる
    def test_空の一覧は両方とも空になる(self):
        self.assertEqual(expiring_items([], "2027-01-10", 7), {"expired": [], "soon": []})

    # 不正な入力は ValueError で拒否する
    def test_不正な入力はValueErrorで拒否する(self):
        bad_cases = [
            ([("牛乳", "2027-02-30")], "2027-01-10", 7),  # 実在しない期限
            ([("", "2027-01-10")], "2027-01-10", 7),      # 空の品名
            ([("牛乳", "2027/01/10")], "2027-01-10", 7),  # 形が違う期限
            ([("牛乳",)], "2027-01-10", 7),               # 組の要素が足りない
            (_ITEMS, "2027-1-10", 7),                     # 今日の形が違う
            (_ITEMS, "2027-01-10", -1),                   # within_days が負
            (_ITEMS, "2027-01-10", True),                 # bool は整数として扱わない
        ]
        for items, today, within in bad_cases:
            with self.subTest(items=items, today=today, within=within):
                with self.assertRaises(ValueError):
                    expiring_items(items, today, within)


if __name__ == "__main__":
    unittest.main()
