#!/usr/bin/env python3
# 行事の出欠の未回答（U4306）の試験: 未回答の名前だけを名簿の順に返すことと、不正な入力で ValueError になること。
# {"責務":{"PendingRsvpTest":"rsvp_pending.pending_rsvp が設計どおりに未回答を返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["未回答の名前を名簿の順に確かめる","全員回答済みと誰も回答していない場合を確かめる","不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rsvp_pending  # noqa: E402


class PendingRsvpTest(unittest.TestCase):
    # {"責務":{"PendingRsvpTest":"未回答の名前の抽出の試験"},"処理":["返り値と例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_未回答の名前だけを名簿の順に返す(self):
        # 名簿の順は回答の順と無関係に保たれる
        roster = ["鈴木", "佐藤", "田中", "高橋"]
        self.assertEqual(rsvp_pending.pending_rsvp(roster, ["田中", "佐藤"]), ["鈴木", "高橋"])
        self.assertEqual(rsvp_pending.pending_rsvp(roster, ["高橋"]), ["鈴木", "佐藤", "田中"])

    def test_全員回答済みなら空の一覧を返す(self):
        self.assertEqual(rsvp_pending.pending_rsvp(["A", "B"], ["B", "A"]), [])

    def test_誰も回答していなければ名簿全員を返す(self):
        self.assertEqual(rsvp_pending.pending_rsvp(("A", "B"), []), ["A", "B"])

    def test_名簿に無い回答者は結果に影響しない(self):
        self.assertEqual(rsvp_pending.pending_rsvp(["A", "B"], ["C"]), ["A", "B"])

    def test_不正な入力はValueErrorにする(self):
        with self.assertRaises(ValueError):
            rsvp_pending.pending_rsvp("A,B", [])
        with self.assertRaises(ValueError):
            rsvp_pending.pending_rsvp(["A"], "A")
        with self.assertRaises(ValueError):
            rsvp_pending.pending_rsvp(["A", 1], [])
        with self.assertRaises(ValueError):
            rsvp_pending.pending_rsvp(["A"], ["A", None])
        with self.assertRaises(ValueError):
            rsvp_pending.pending_rsvp(["A", "A"], [])


if __name__ == "__main__":
    unittest.main()
