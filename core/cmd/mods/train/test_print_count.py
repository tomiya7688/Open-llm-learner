#!/usr/bin/env python3
# 印刷の用紙の枚数の試験: 片面・両面の枚数、部数との掛け算、不正な入力の拒否。
# {"責務":{"PrintCountTest":"sheets_needed が用紙の枚数を正しく求め、不正な入力を拒否することを確かめる"},
#  "処理":["片面の枚数を確かめる","両面は頁数を二で割って切り上げることを確かめる","部数との掛け算を確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from print_count import sheets_needed  # noqa: E402


class PrintCountTest(unittest.TestCase):
    # {"責務":{"PrintCountTest":"用紙の枚数の試験"},"処理":["片面・両面・部数・不正な入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_片面は頁数がそのまま枚数になる(self):
        # {"責務":{"test_片面は頁数がそのまま枚数になる":"片面は一頁一枚になることを確かめる"},"処理":["片面で 5 頁・1 部を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(sheets_needed(1, 5, False), 5)

    def test_両面は頁数を二で割って切り上げる(self):
        # {"責務":{"test_両面は頁数を二で割って切り上げる":"両面の切り上げを確かめる"},"処理":["偶数頁と奇数頁を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(sheets_needed(1, 4, True), 2)
        self.assertEqual(sheets_needed(1, 5, True), 3)
        self.assertEqual(sheets_needed(1, 1, True), 1)

    def test_部数を掛けて合計する(self):
        # {"責務":{"test_部数を掛けて合計する":"部数との掛け算を確かめる"},"処理":["3 部・7 頁の両面を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(sheets_needed(3, 7, True), 12)
        self.assertEqual(sheets_needed(3, 7, False), 21)

    def test_不正な入力はValueErrorになる(self):
        # {"責務":{"test_不正な入力はValueErrorになる":"範囲外・型違いを拒否することを確かめる"},"処理":["部数0・頁数0・小数・真偽値を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        for args in [(0, 3, False), (1, 0, False), (1.5, 3, False), (True, 3, False), (1, 3, 1)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    sheets_needed(*args)


if __name__ == "__main__":
    unittest.main()
