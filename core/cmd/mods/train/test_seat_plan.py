#!/usr/bin/env python3
# 座席の割り当ての試験: 名前の順の番号、空の一覧、座席不足・重複・空の名前の拒否。
# {"責務":{"SeatPlanTest":"assign_seats が名前の順に座席を割り当て、不正な入力を拒否することを確かめる"},
#  "処理":["名前の順に番号が付くことを確かめる","空の一覧を確かめる","座席不足・重複・空の名前が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seat_plan import assign_seats  # noqa: E402


class SeatPlanTest(unittest.TestCase):
    # {"責務":{"SeatPlanTest":"座席の割り当ての試験"},"処理":["割り当ての結果と不正な入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_名前の順に座席番号を付ける(self):
        # {"責務":{"test_名前の順に座席番号を付ける":"入力の順に関係なく名前の順になることを確かめる"},"処理":["順不同の名前を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        rows = assign_seats(["佐藤", "田中", "伊藤"], 5)
        self.assertEqual(rows, [
            {"名前": "伊藤", "座席": 1},
            {"名前": "佐藤", "座席": 2},
            {"名前": "田中", "座席": 3},
        ])

    def test_名前が空の時は空の表を返す(self):
        # {"責務":{"test_名前が空の時は空の表を返す":"空の一覧で空の表になることを確かめる"},"処理":["空の一覧を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(assign_seats([], 0), [])

    def test_座席の数が名前の数より少ない時は拒否する(self):
        # {"責務":{"test_座席の数が名前の数より少ない時は拒否する":"座席不足で ValueError になることを確かめる"},"処理":["名前二つに座席一つを渡す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            assign_seats(["田中", "佐藤"], 1)

    def test_重複や空の名前は拒否する(self):
        # {"責務":{"test_重複や空の名前は拒否する":"重複・空の名前・型違いで ValueError になることを確かめる"},"処理":["重複・空・数値の名前を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        for names in [["田中", "田中"], ["田中", ""], [1, "佐藤"]]:
            with self.subTest(names=names):
                with self.assertRaises(ValueError):
                    assign_seats(names, 5)


if __name__ == "__main__":
    unittest.main()
