"""checklist の試験（U4203）。"""

import unittest

from checklist import unchecked_items


class ChecklistTest(unittest.TestCase):
    # 試験: 未チェックの項目だけを順に返す
    def test_未チェックの項目だけを順に返す(self):
        items = ["財布", "保険証", "お薬手帳", "眼鏡"]
        result = unchecked_items(items, ["保険証"])
        self.assertEqual(result, ["財布", "お薬手帳", "眼鏡"])

    # 試験: 全部チェック済みなら空の一覧
    def test_全部チェック済みなら空(self):
        self.assertEqual(unchecked_items(["財布"], ["財布"]), [])

    # 試験: 項目が重複していれば ValueError
    def test_項目が重複すればValueError(self):
        with self.assertRaises(ValueError):
            unchecked_items(["財布", "財布"], [])

    # 試験: 確認表に無い項目をチェックしたら ValueError
    def test_未知のチェック項目はValueError(self):
        with self.assertRaises(ValueError):
            unchecked_items(["財布"], ["鍵"])

    # 試験: 文字列でない要素は ValueError
    def test_要素が文字列でなければValueError(self):
        with self.assertRaises(ValueError):
            unchecked_items(["財布", 1], [])
        with self.assertRaises(ValueError):
            unchecked_items("財布", [])


if __name__ == "__main__":
    unittest.main()
