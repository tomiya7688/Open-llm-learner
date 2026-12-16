#!/usr/bin/env python3
# 回覧の既読確認の試験: 未読の名前の抽出、名簿の順、既読の名前が名簿にない場合の例外。
# {"責務":{"CircularReadTest":"unread_members が名簿の順に未読の名前だけを返し、不正な入力で例外にすることを確かめる"},
#  "処理":["未読の名前だけを名簿の順に返すことを確かめる","既読が名簿にない・名簿が重複する場合に例外になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import circular_read  # noqa: E402


class CircularReadTest(unittest.TestCase):
    # {"責務":{"CircularReadTest":"回覧の既読確認の試験をまとめる"},"処理":["未読の抽出と例外の試験を実行する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_unread_in_roster_order(self):
        # {"責務":{"test_unread_in_roster_order":"未読の名前だけを名簿の順に返す"},"処理":["既読を除いた未読を名簿の順に確かめる","既読が空なら全員が未読になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        roster = ["山田", "佐藤", "鈴木", "高橋"]
        # 既読の順が違っても、結果は名簿の順
        self.assertEqual(
            circular_read.unread_members(roster, ["鈴木", "山田"]),
            ["佐藤", "高橋"],
        )
        # 既読が空なら全員が未読
        self.assertEqual(circular_read.unread_members(roster, []), roster)
        # 全員既読なら未読は空
        self.assertEqual(circular_read.unread_members(roster, roster), [])

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"既読が名簿にない・名簿の重複で ValueError になる"},"処理":["名簿にない既読と重複する名簿を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            circular_read.unread_members(["A", "B"], ["C"])
        with self.assertRaises(ValueError):
            circular_read.unread_members(["A", "A"], [])
        with self.assertRaises(ValueError):
            circular_read.unread_members(["A"], "A")


if __name__ == "__main__":
    unittest.main()
