#!/usr/bin/env python3
# 介護の記録の日別集計（U4310）の試験: 日ごとに項目の回数を数えて返すことと、不正な入力で ValueError になること。
# {"責務":{"CareNoteTest":"care_note.care_summary が日ごとの項目の回数を返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["日ごとに項目の回数を数えることを確かめる","並びが日付の昇順と項目の名前順になることを確かめる","不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import care_note  # noqa: E402


class CareNoteTest(unittest.TestCase):
    # {"責務":{"CareNoteTest":"介護の記録の日別集計の試験"},"処理":["返り値と例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_日ごとに項目の回数を数えて返す(self):
        notes = [
            ("2026-04-01", "食事"),
            ("2026-04-01", "服薬"),
            ("2026-04-01", "食事"),
            ("2026-04-02", "服薬"),
        ]
        self.assertEqual(
            care_note.care_summary(notes),
            {"2026-04-01": {"服薬": 1, "食事": 2}, "2026-04-02": {"服薬": 1}},
        )

    def test_日付は昇順_項目は名前順に並べる(self):
        notes = [("2026-04-03", "排泄"), ("2026-04-01", "食事"), ("2026-04-01", "入浴")]
        result = care_note.care_summary(notes)
        self.assertEqual(list(result), ["2026-04-01", "2026-04-03"])
        self.assertEqual(list(result["2026-04-01"]), ["入浴", "食事"])

    def test_空の一覧は空を返す(self):
        self.assertEqual(care_note.care_summary([]), {})

    def test_不正な入力はValueErrorにする(self):
        with self.assertRaises(ValueError):
            care_note.care_summary("食事")
        with self.assertRaises(ValueError):
            care_note.care_summary([("2026-04-01",)])
        with self.assertRaises(ValueError):
            care_note.care_summary([("2026-13-01", "食事")])
        with self.assertRaises(ValueError):
            care_note.care_summary([("2026-04-01", "")])
        with self.assertRaises(ValueError):
            care_note.care_summary([("2026-04-01", None)])


if __name__ == "__main__":
    unittest.main()
