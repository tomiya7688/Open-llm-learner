# 花束の本数（U5208）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"bouquet_stem_count の計算結果と拒否する入力を試験する"}}
import unittest

from bouquet_stem_count import bouquet_stem_count


class BouquetStemCountTest(unittest.TestCase):
    # {"責務":{"BouquetStemCountTest":"bouquet_stem_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 予算から包装を引いて、花一本の値段で割った本数になる
    def test_budget_minus_wrap_divided_by_stem(self):
        # 予算 3000 円から包装 500 円を引くと 2500 円。一本 300 円なら 8 本（8.33 を切り捨て）
        result = bouquet_stem_count(3000, 300, 500)
        self.assertEqual(result["本数"], 8)

    # 試験名: 割り切れる時はちょうどの本数になる
    def test_exact_division(self):
        result = bouquet_stem_count(1000, 200, 0)
        self.assertEqual(result["本数"], 5)

    # 試験名: 予算が包装の値段より少ない時は 0 本
    def test_budget_below_wrap_gives_zero(self):
        result = bouquet_stem_count(300, 100, 500)
        self.assertEqual(result, {"本数": 0, "表示": "0 本"})

    # 試験名: 表示の形は「数字 本」で、単位は本
    def test_display_uses_stem_unit(self):
        result = bouquet_stem_count(3000, 300, 500)
        self.assertEqual(result["表示"], "8 本")

    # 試験名: 花一本の値段が 0 以下、または負の金額は拒否する
    def test_rejects_invalid_prices(self):
        with self.assertRaises(ValueError):
            bouquet_stem_count(3000, 0, 500)
        with self.assertRaises(ValueError):
            bouquet_stem_count(-1, 300, 500)
        with self.assertRaises(ValueError):
            bouquet_stem_count(3000, 300, -1)

    # 試験名: 整数でない値と真偽値は拒否する
    def test_rejects_non_integer_values(self):
        with self.assertRaises(ValueError):
            bouquet_stem_count(3000.5, 300, 500)
        with self.assertRaises(ValueError):
            bouquet_stem_count(3000, True, 500)
        with self.assertRaises(ValueError):
            bouquet_stem_count("3000", 300, 500)


if __name__ == "__main__":
    unittest.main()
