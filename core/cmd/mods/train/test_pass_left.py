#!/usr/bin/env python3
# 定期券・回数券の残り回数（U4416）の試験。残りの計算と、利用が総数を超えた時の警告、不正な入力の拒否を確かめる。
# {"責務":{"PassLeftTest":"残り回数の計算、警告、入力の検査を確かめる"},
#  "処理":["利用が総数を超える時は残りを 0 にして警告を返す","通常の時は残りと警告なしを返す","不正な入力を ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pass_left  # noqa: E402


class PassLeftTest(unittest.TestCase):
    # {"責務":{"test_利用が総数を超える時は残りを0にして警告を返す":"超過時の残りと警告を確かめる"},
    #  "処理":["総数 10 に対し利用 12 の時、残り 0・警告真を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_利用が総数を超える時は残りを0にして警告を返す(self):
        self.assertEqual(pass_left.rides_left(10, 12), (0, True))

    # {"責務":{"test_通常の時は残りと警告なしを返す":"通常時の残りを確かめる"},
    #  "処理":["総数 10 に対し利用 4 の時、残り 6・警告偽を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_通常の時は残りと警告なしを返す(self):
        self.assertEqual(pass_left.rides_left(10, 4), (6, False))

    # {"責務":{"test_不正な入力を拒否する":"負の値・整数でない値を ValueError にすることを確かめる"},
    #  "処理":["負の値と bool と小数を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            pass_left.rides_left(-1, 0)
        with self.assertRaises(ValueError):
            pass_left.rides_left(True, 0)
        with self.assertRaises(ValueError):
            pass_left.rides_left(10, 1.5)


if __name__ == "__main__":
    unittest.main()
