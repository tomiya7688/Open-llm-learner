#!/usr/bin/env python3
# 会費の未払い一覧の試験: 未納の会員だけを名前順に返すこと、不正な入力の例外。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dues_unpaid  # noqa: E402


class DuesUnpaidTest(unittest.TestCase):
    # {"責務":{"DuesUnpaidTest":"会費の未払い一覧の試験"},"処理":["未納の抽出と名前順を確かめる","不正な入力が例外になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_未納の会員だけを名前順に返す(self):
        # {"責務":{"test_未納の会員だけを名前順に返す":"納入済みを除き、未納の会員が名前順に並ぶことを確かめる"},"処理":["名簿の順を変えて未納を抽出する","納入済みの名前が結果に残らないことを確かめる","入力の一覧が変わらないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        members = ["佐藤", "鈴木", "田中", "阿部"]
        paid = ["鈴木"]
        # 未納は 佐藤・田中・阿部。名前の順（文字の順）に並ぶ
        self.assertEqual(dues_unpaid.unpaid_dues(members, paid), sorted(["佐藤", "田中", "阿部"]))
        self.assertEqual(members, ["佐藤", "鈴木", "田中", "阿部"])
        self.assertEqual(dues_unpaid.unpaid_dues(["b", "a"], []), ["a", "b"])

    def test_不正な入力は例外にする(self):
        # {"責務":{"test_不正な入力は例外にする":"名簿の重複・空の名前・一覧でない入力が ValueError になることを確かめる"},"処理":["名簿に重複がある場合を試す","空の名前を試す","一覧でない入力を試す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            dues_unpaid.unpaid_dues(["a", "a"], [])
        with self.assertRaises(ValueError):
            dues_unpaid.unpaid_dues(["a", ""], [])
        with self.assertRaises(ValueError):
            dues_unpaid.unpaid_dues("a", [])


if __name__ == "__main__":
    unittest.main()
