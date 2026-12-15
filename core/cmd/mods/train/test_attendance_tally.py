#!/usr/bin/env python3
# 出席の集計（U3603）の試験: 出席回数と出席率、回ごとの人数、記号の両形式、回の数の不一致、不正な入力。
# {"責務":{"AttendanceTallyTest":"attendance_tally.tally が設計どおりの集計と ValueError を返すことを確かめる"},
#  "処理":["出席回数・出席率・回ごとの人数を確かめる","o/x と true/false の両方を確かめる","回の数の不一致と不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attendance_tally  # noqa: E402


class AttendanceTallyTest(unittest.TestCase):
    # {"責務":{"AttendanceTallyTest":"出席の集計の試験"},"処理":["集計結果とエラーを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_counts_rates_and_per_session(self):
        # {"責務":{"test_counts_rates_and_per_session":"出席回数・出席率・回ごとの人数を確かめる"},"処理":["3回中2回の出席率 66.7 と回ごとの人数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = attendance_tally.tally({
            "Aさん": ["o", "x", "o"],
            "Bさん": ["o", "o", "x"],
        })
        self.assertEqual(r["sessions"], 3)
        self.assertEqual(r["participants"]["Aさん"], {"attended": 2, "rate": 66.7})
        self.assertEqual(r["participants"]["Bさん"], {"attended": 2, "rate": 66.7})
        self.assertEqual(r["per_session"], [2, 1, 1])

    def test_bool_marks_same_as_letters(self):
        # {"責務":{"test_bool_marks_same_as_letters":"true・false の記号が o・x と同じ結果になることを確かめる"},"処理":["真偽値の列で 1 回全員出席の率 100.0 を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = attendance_tally.tally({"A": [True, True], "B": ["o", True]})
        self.assertEqual(r["participants"]["A"]["rate"], 100.0)
        self.assertEqual(r["participants"]["B"]["attended"], 2)
        self.assertEqual(r["per_session"], [2, 2])

    def test_rate_rounds_to_one_decimal(self):
        # {"責務":{"test_rate_rounds_to_one_decimal":"出席率が小数第1位に四捨五入されることを確かめる"},"処理":["1回中 0 回の 0.0 と 6 回中 1 回の 16.7 を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = attendance_tally.tally({"A": ["x", "x", "x", "x", "x", "o"]})
        self.assertEqual(r["participants"]["A"]["rate"], 16.7)
        r2 = attendance_tally.tally({"B": ["x"]})
        self.assertEqual(r2["participants"]["B"]["rate"], 0.0)

    def test_empty_input(self):
        # {"責務":{"test_empty_input":"空の入力は回の数 0・出席人数の列が空になることを確かめる"},"処理":["空の辞書の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = attendance_tally.tally({})
        self.assertEqual(r, {"sessions": 0, "participants": {}, "per_session": []})

    def test_mismatched_session_count_raises(self):
        # {"責務":{"test_mismatched_session_count_raises":"回の数が揃わない時に ValueError になることを確かめる"},"処理":["長さの違う列を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            attendance_tally.tally({"A": ["o", "x"], "B": ["o"]})

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"不正な記号・列でない値・文字列でない名前が ValueError になることを確かめる"},"処理":["知らない記号・数・列でない入力・名前の型を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_inputs = [
            {"A": ["O"]},
            {"A": [1]},
            {"A": "o"},
            {1: ["o"]},
        ]
        for bad in bad_inputs:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    attendance_tally.tally(bad)
        with self.assertRaises(ValueError):
            attendance_tally.tally([("A", ["o"])])


if __name__ == "__main__":
    unittest.main()
