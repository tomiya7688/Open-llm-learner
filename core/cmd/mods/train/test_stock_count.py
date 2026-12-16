#!/usr/bin/env python3
# 棚卸しの数の差（U4417）の試験。差がある品目だけを返すこと、帳簿に無い品目の拒否を確かめる。
# {"責務":{"StockCountTest":"差の計算、品目の対応の検査を確かめる"},
#  "処理":["差がある品目だけを返す","帳簿に無い品目を ValueError にする","実数の無い品目を ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stock_count  # noqa: E402


class StockCountTest(unittest.TestCase):
    # {"責務":{"test_差がある品目だけを返す":"差の符号と、差が 0 の品目を除くことを確かめる"},
    #  "処理":["帳簿と実数を渡し、差が 0 でない品目と差の数を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_差がある品目だけを返す(self):
        book = {"りんご": 10, "みかん": 5, "なし": 3}
        actual = {"りんご": 10, "みかん": 4, "なし": 5}
        self.assertEqual(stock_count.count_difference(book, actual), ({"みかん": -1, "なし": 2}, 2))

    # {"責務":{"test_帳簿に無い品目を拒否する":"帳簿に無い実数の品目が ValueError になることを確かめる"},
    #  "処理":["帳簿に無い品目を含む実数を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_帳簿に無い品目を拒否する(self):
        with self.assertRaises(ValueError):
            stock_count.count_difference({"りんご": 1}, {"りんご": 1, "ばなな": 2})

    # {"責務":{"test_実数の無い品目を拒否する":"実数に無い帳簿の品目が ValueError になることを確かめる"},
    #  "処理":["実数に無い品目を含む帳簿を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_実数の無い品目を拒否する(self):
        with self.assertRaises(ValueError):
            stock_count.count_difference({"りんご": 1, "なし": 2}, {"りんご": 1})


if __name__ == "__main__":
    unittest.main()
