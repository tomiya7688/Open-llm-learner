#!/usr/bin/env python3
# wire_unread_members.run の試験。正常系、型の誤り、キー欠落、params の不変を確かめる。
# {"責務":{"WireUnreadMembersTest":"run が unread_members の結果を包み、不正な入力で例外にし、params を変えないことを確かめる"},
#  "処理":["正常系の戻り値を確かめる","dict でない入力で TypeError を確かめる","キー欠落で ValueError を確かめる","params が変わらないことを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{}}

import copy
import unittest

import circular_read
import wire_unread_members


class WireUnreadMembersTest(unittest.TestCase):
    # 正常系・型の誤り・キー欠落・params の不変を検査する試験の集まり

    def test_run_returns_same_as_unread_members(self):
        # 正常系: 戻り値が unread_members の結果を unread キーで包んだものと一致する
        roster = ["山田", "鈴木", "佐藤"]
        read = ["鈴木"]
        expected = circular_read.unread_members(roster, read)
        result = wire_unread_members.run({"roster": roster, "read": read})
        self.assertEqual(result, {"unread": expected})
        self.assertEqual(result, {"unread": ["山田", "佐藤"]})

    def test_run_raises_type_error_for_non_dict(self):
        # dict でない入力（一覧・文字列・None）は TypeError にする
        for bad in (["roster", "read"], "roster", None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire_unread_members.run(bad)

    def test_run_raises_value_error_for_missing_keys(self):
        # roster か read のキーが無いと ValueError にする
        with self.assertRaises(ValueError):
            wire_unread_members.run({"read": []})
        with self.assertRaises(ValueError):
            wire_unread_members.run({"roster": ["A"]})
        with self.assertRaises(ValueError):
            wire_unread_members.run({})

    def test_run_does_not_change_params(self):
        # params の中身（名簿・既読の一覧を含む）は呼び出し前後で変わらない
        params = {"roster": ["A", "B", "C"], "read": ["B"]}
        before = copy.deepcopy(params)
        wire_unread_members.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
