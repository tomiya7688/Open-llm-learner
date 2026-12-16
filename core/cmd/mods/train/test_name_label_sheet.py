#!/usr/bin/env python3
# 名札の並び（U4214）の試験。ページ分け、空欄の埋め方、入力の拒否を確かめる。
# {"責務":{"NameLabelSheetTest":"ページ分けと空欄の埋め方、入力の検査を確かめる"},
#  "処理":["割り切れない件数で最後のページが空欄で埋まることを見る","空の一覧を確かめる","不正な入力を ValueError で拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import name_label_sheet  # noqa: E402


class NameLabelSheetTest(unittest.TestCase):
    # {"責務":{"NameLabelSheetTest":"名札の並びの試験をまとめる"},"処理":[],"引数":[],"戻り値":[]}

    # {"責務":{"test_ページ分けと空欄の埋め方を検査する":"件数が枚数で割り切れない時、最後のページが空文字で埋まることを確かめる"},
    #  "処理":["五件を二枚ずつに分ける","最後のページの空欄が空文字になることを見る"],"引数":[],"戻り値":[]}
    def test_ページ分けと空欄の埋め方を検査する(self):
        pages = name_label_sheet.label_sheet(["a", "b", "c", "d", "e"], 2)
        self.assertEqual(pages, [["a", "b"], ["c", "d"], ["e", ""]])

    # {"責務":{"test_名前が無ければページも無い":"空の一覧で空の結果が返ることを確かめる"},
    #  "処理":["空の一覧を渡す","空の一覧が返ることを見る"],"引数":[],"戻り値":[]}
    def test_名前が無ければページも無い(self):
        self.assertEqual(name_label_sheet.label_sheet([], 3), [])

    # {"責務":{"test_不正な入力を拒否する":"枚数の誤り・空の名前・一覧でない値を ValueError にすることを確かめる"},
    #  "処理":["各の不正な入力を渡す","ValueError が出ることを見る"],"引数":[],"戻り値":[]}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            name_label_sheet.label_sheet(["a"], 0)
        with self.assertRaises(ValueError):
            name_label_sheet.label_sheet(["a"], True)
        with self.assertRaises(ValueError):
            name_label_sheet.label_sheet(["a", ""], 2)
        with self.assertRaises(ValueError):
            name_label_sheet.label_sheet(["a", 3], 2)
        with self.assertRaises(ValueError):
            name_label_sheet.label_sheet("abc", 2)


if __name__ == "__main__":
    unittest.main()
