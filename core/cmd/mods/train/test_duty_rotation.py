#!/usr/bin/env python3
# 当番の回し順の試験: 開始から一周する順、開始番号の範囲、名簿の不正な入力の例外。
# {"責務":{"DutyRotationTest":"rotation_order が名簿の順に開始から一周する順を返し、不正な入力で例外にすることを確かめる"},
#  "処理":["開始番号ごとの一周の順を確かめる","開始番号の範囲外と名簿の不正で例外になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duty_rotation  # noqa: E402


class DutyRotationTest(unittest.TestCase):
    # {"責務":{"DutyRotationTest":"当番の回し順の試験をまとめる"},"処理":["回し順と例外の試験を実行する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_rotation_from_start(self):
        # {"責務":{"test_rotation_from_start":"名簿の順に開始から一周する順を返す"},"処理":["開始番号 1・2・末尾の順を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        roster = ["山田", "佐藤", "鈴木"]
        self.assertEqual(duty_rotation.rotation_order(roster, 1), ["山田", "佐藤", "鈴木"])
        self.assertEqual(duty_rotation.rotation_order(roster, 2), ["佐藤", "鈴木", "山田"])
        self.assertEqual(duty_rotation.rotation_order(roster, 3), ["鈴木", "山田", "佐藤"])

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"開始番号の範囲外・名簿の不正で ValueError になる"},"処理":["範囲外の開始番号、空の名簿、重複を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        roster = ["A", "B"]
        with self.assertRaises(ValueError):
            duty_rotation.rotation_order(roster, 0)
        with self.assertRaises(ValueError):
            duty_rotation.rotation_order(roster, 3)
        with self.assertRaises(ValueError):
            duty_rotation.rotation_order([], 1)
        with self.assertRaises(ValueError):
            duty_rotation.rotation_order(["A", "A"], 1)


if __name__ == "__main__":
    unittest.main()
