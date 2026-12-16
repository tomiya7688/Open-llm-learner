#!/usr/bin/env python3
# shopping_merge.merge_shopping の試験。同じ材料の量の加算と名前順、不正な入力の ValueError を確かめる。
import unittest
from decimal import Decimal

from shopping_merge import merge_shopping


class MergeShoppingTest(unittest.TestCase):
    # {"責務":{"MergeShoppingTest":"merge_shopping の量の加算、名前順、不正入力の扱いを試験する"},"フィールド":{}}

    def test_同じ材料の量を足して名前順に返す(self):
        menus = [
            {"items": [
                {"name": "玉ねぎ", "amount": 2, "unit": "個"},
                {"name": "牛乳", "amount": 200, "unit": "ml"},
            ]},
            {"items": [
                {"name": "玉ねぎ", "amount": 1, "unit": "個"},
                {"name": "卵", "amount": 0.5, "unit": "個"},
            ]},
        ]
        result = merge_shopping(menus)
        # 名前順（卵・牛乳・玉ねぎ）に並び、同じ玉ねぎは 2 + 1 = 3 個になる
        self.assertEqual(
            result,
            [
                {"name": "卵", "amount": Decimal("0.5"), "unit": "個"},
                {"name": "牛乳", "amount": Decimal("200"), "unit": "ml"},
                {"name": "玉ねぎ", "amount": Decimal("3"), "unit": "個"},
            ],
        )

    def test_空の献立の一覧は空のlistを返す(self):
        self.assertEqual(merge_shopping([]), [])

    def test_同じ材料で単位が違うとValueError(self):
        menus = [
            {"items": [{"name": "牛乳", "amount": 200, "unit": "ml"}]},
            {"items": [{"name": "牛乳", "amount": 1, "unit": "本"}]},
        ]
        with self.assertRaises(ValueError):
            merge_shopping(menus)

    def test_不正な材料はValueError(self):
        # 量が 0 以下
        with self.assertRaises(ValueError):
            merge_shopping([{"items": [{"name": "卵", "amount": 0, "unit": "個"}]}])
        # 名前が空
        with self.assertRaises(ValueError):
            merge_shopping([{"items": [{"name": " ", "amount": 1, "unit": "個"}]}])
        # items が無い
        with self.assertRaises(ValueError):
            merge_shopping([{"name": "卵"}])


if __name__ == "__main__":
    unittest.main()
