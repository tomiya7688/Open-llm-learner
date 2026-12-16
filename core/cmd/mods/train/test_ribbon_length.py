# ribbon_length（U5012）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"リボンの長さの計算、結び目の数の検査、入力の検査を試験する"}}
import unittest

from ribbon_length import ribbon_length


class RibbonLengthTest(unittest.TestCase):
    # {"責務":{"RibbonLengthTest":"ribbon_length の計算結果と拒否する入力を試験する"}}

    # 試験名: 周りに巻き数を掛け、結び目一つ分（10 センチ）を足す
    def test_girth_times_wraps_plus_knots(self):
        # 縦 20、横 10 の周りは 60。二巻きで 120。結び目二つで 20 を足して 140
        result = ribbon_length(20, 10, 2, 2)
        self.assertEqual(result, {"長さ(cm)": 140.0})

    # 試験名: 結び目が無い時は、周りに巻き数を掛けた長さだけになる
    def test_no_knot(self):
        result = ribbon_length(20, 10, 1, 0)
        self.assertEqual(result, {"長さ(cm)": 60.0})

    # 試験名: 小数の入力でも結果は小数第一位に四捨五入される
    def test_rounds_to_one_decimal(self):
        # 縦 10.25、横 0.5 の周りは 21.5。巻き数一、結び目なし
        result = ribbon_length(10.25, 0.5, 1, 0)
        self.assertEqual(result, {"長さ(cm)": 21.5})

    # 試験名: 結果の単位（センチメートル）と値の型を確かめる
    def test_unit_key_and_float_type(self):
        result = ribbon_length(5, 5, 1, 1)
        self.assertEqual(list(result.keys()), ["長さ(cm)"])
        self.assertIsInstance(result["長さ(cm)"], float)

    # 試験名: 寸法や巻き数が 0 以下、または数値でない時は拒否する
    def test_rejects_non_positive_or_non_number(self):
        with self.assertRaises(ValueError):
            ribbon_length(0, 10, 1, 0)
        with self.assertRaises(ValueError):
            ribbon_length(10, -1, 1, 0)
        with self.assertRaises(ValueError):
            ribbon_length(10, 10, 0, 0)
        with self.assertRaises(ValueError):
            ribbon_length("10", 10, 1, 0)
        with self.assertRaises(ValueError):
            ribbon_length(10, True, 1, 0)

    # 試験名: 結び目の数が負、または整数でない時は拒否する
    def test_rejects_bad_knot_count(self):
        with self.assertRaises(ValueError):
            ribbon_length(10, 10, 1, -1)
        with self.assertRaises(ValueError):
            ribbon_length(10, 10, 1, 1.5)
        with self.assertRaises(ValueError):
            ribbon_length(10, 10, 1, True)


if __name__ == "__main__":
    unittest.main()
