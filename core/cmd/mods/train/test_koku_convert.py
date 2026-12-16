# koku_convert（U4812）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"石から俵への換算、小数第一位の四捨五入、負の数の拒否を試験する"}}
import unittest

from koku_convert import koku_convert


class KokuConvertTest(unittest.TestCase):
    # {"責務":{"KokuConvertTest":"koku_convert の換算結果と拒否する入力を試験する"}}

    # 試験名: 一石は 2.5 俵になる（150 を 60 で割った値）
    def test_one_koku_is_two_point_five_bales(self):
        self.assertEqual(koku_convert(1), 2.5)
        self.assertEqual(koku_convert(4), 10.0)

    # 試験名: 小数第一位に四捨五入する
    def test_rounds_to_one_decimal_place(self):
        # 0.1 石は 0.25 俵なので、四捨五入して 0.3
        self.assertEqual(koku_convert(0.1), 0.3)
        # 0.3 石は 0.75 俵なので、四捨五入して 0.8
        self.assertEqual(koku_convert(0.3), 0.8)

    # 試験名: 負の数と数値でない値は ValueError
    def test_negative_or_non_numeric_raises(self):
        with self.assertRaises(ValueError):
            koku_convert(-1)
        with self.assertRaises(ValueError):
            koku_convert("1")
        with self.assertRaises(ValueError):
            koku_convert(float("nan"))


if __name__ == "__main__":
    unittest.main()
