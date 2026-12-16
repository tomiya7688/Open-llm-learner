"""circulation_order の試験。"""

import unittest

from circulation_order import circulation_plan


class TestCirculationOrder(unittest.TestCase):
    # 全員が一回ずつ回り、開始の人から始まる
    def test_全員が一回ずつ回り開始の人から始まる(self):
        members = ["田中", "佐藤", "鈴木", "高橋"]
        order = circulation_plan(members, "鈴木")
        # 開始の人から始まる
        self.assertEqual(order[0], "鈴木")
        # 全員が一回ずつ入る
        self.assertEqual(sorted(order), sorted(members))
        self.assertEqual(order, ["鈴木", "高橋", "田中", "佐藤"])

    # 開始の人が先頭の時は元の順番のまま返す
    def test_開始の人が先頭の時は元の順番のまま返す(self):
        self.assertEqual(circulation_plan(["A", "B", "C"], "A"), ["A", "B", "C"])

    # 元の一覧は変更しない
    def test_元の一覧は変更しない(self):
        members = ["A", "B", "C"]
        circulation_plan(members, "C")
        self.assertEqual(members, ["A", "B", "C"])

    # 不正な入力は ValueError で拒否する
    def test_不正な入力はValueErrorで拒否する(self):
        bad_cases = [
            ([], "A"),             # 空の一覧
            (["A", "A"], "A"),     # 重複
            (["A", ""], "A"),      # 空の名前
            (["A", 1], "A"),       # 文字列でない名前
            (["A", "B"], "C"),     # 開始の人が一覧にない
            ("AB", "A"),           # 一覧が list ではない
            (["A", "B"], None),    # 開始の人が文字列でない
        ]
        for members, start in bad_cases:
            with self.subTest(members=members, start=start):
                with self.assertRaises(ValueError):
                    circulation_plan(members, start)


if __name__ == "__main__":
    unittest.main()
