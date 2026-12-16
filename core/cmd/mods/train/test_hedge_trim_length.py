# hedge_trim_length（U5009）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"生垣の剪定の面積と長さを求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from hedge_trim_length import hedge_trim_length


class HedgeTrimLengthTest(unittest.TestCase):
    # {"責務":{"HedgeTrimLengthTest":"hedge_trim_length の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 刈る面積は長さに刈る高さを掛けて求め、刈る長さは生垣の長さと等しくする
    def test_area_and_length_formula(self):
        # 長さ 10 m、高さ 2 m、刈る高さ 0.5 m なら面積 5.0 m2、刈る長さ 10 m
        self.assertEqual(hedge_trim_length(10, 2, 0.5), {"刈る面積": 5.0, "刈る長さ": 10})

    # 試験名: 単位（面積は平方メートル、長さはメートル）と表示の形（キー二つ、面積は小数第二位）を確かめる
    def test_output_shape_and_unit(self):
        result = hedge_trim_length(7.5, 1.8, 0.333)
        self.assertEqual(set(result.keys()), {"刈る面積", "刈る長さ"})
        # 7.5 × 0.333 = 2.4975 → 小数第二位で 2.50
        self.assertEqual(result["刈る面積"], 2.5)
        self.assertEqual(result["刈る長さ"], 7.5)

    # 試験名: 刈る高さが生垣の高さを超える時は ValueError にする
    def test_rejects_cut_height_above_hedge(self):
        with self.assertRaises(ValueError):
            hedge_trim_length(10, 2, 2.5)

    # 試験名: 長さ・高さ・刈る高さが 0 以下の時は ValueError にする
    def test_rejects_non_positive(self):
        with self.assertRaises(ValueError):
            hedge_trim_length(0, 2, 0.5)
        with self.assertRaises(ValueError):
            hedge_trim_length(10, -2, 0.5)
        with self.assertRaises(ValueError):
            hedge_trim_length(10, 2, 0)

    # 試験名: 数値でない入力は ValueError にする
    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            hedge_trim_length("10", 2, 0.5)
        with self.assertRaises(ValueError):
            hedge_trim_length(10, True, 0.5)
        with self.assertRaises(ValueError):
            hedge_trim_length(10, 2, float("inf"))


if __name__ == "__main__":
    unittest.main()
