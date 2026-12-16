# otoshidama_bags（U5022）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"お年玉の袋の数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from otoshidama_bags import otoshidama_bags


class OtoshidamaBagsTest(unittest.TestCase):
    # {"責務":{"OtoshidamaBagsTest":"otoshidama_bags の計算結果、切り上げ、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 予備は人数に割合を掛けて切り上げ、必要な数は人数と予備の和とする
    def test_formula_with_typical_values(self):
        # 5 人、予備 10% なら予備は 0.5 を切り上げて 1、必要な数は 6
        self.assertEqual(otoshidama_bags(5, 0.1), {"必要な数": 6, "予備": 1})
        # 10 人、予備 20% なら予備は 2、必要な数は 12
        self.assertEqual(otoshidama_bags(10, 0.2), {"必要な数": 12, "予備": 2})
        # 予備の割合が 0 なら予備は 0
        self.assertEqual(otoshidama_bags(7, 0), {"必要な数": 7, "予備": 0})

    # 試験名: 割合を掛けた結果がちょうど整数になる時は切り上げで余計な 1 枚を足さない
    def test_exact_multiple_is_not_rounded_up(self):
        # 10 人、予備 30% は 3.0 ちょうどで、二進の誤差で 4 にならない
        self.assertEqual(otoshidama_bags(10, 0.3), {"必要な数": 13, "予備": 3})

    # 試験名: 0 人のときは 0 枚を返す
    def test_zero_children(self):
        self.assertEqual(otoshidama_bags(0, 0.5), {"必要な数": 0, "予備": 0})

    # 試験名: 負の人数、範囲外の割合は ValueError にする
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            otoshidama_bags(-1, 0.1)
        with self.assertRaises(ValueError):
            otoshidama_bags(5, -0.1)
        with self.assertRaises(ValueError):
            otoshidama_bags(5, 1.2)

    # 試験名: 整数でない人数、数値でない割合、有限でない割合は ValueError にする
    def test_rejects_non_numeric_or_non_finite(self):
        with self.assertRaises(ValueError):
            otoshidama_bags(2.5, 0.1)
        with self.assertRaises(ValueError):
            otoshidama_bags(True, 0.1)
        with self.assertRaises(ValueError):
            otoshidama_bags(5, "0.1")
        with self.assertRaises(ValueError):
            otoshidama_bags(5, float("nan"))

    # 試験名: 結果は整数（枚）で返す
    def test_result_is_integer_bags(self):
        result = otoshidama_bags(5, 0.1)
        self.assertIsInstance(result["必要な数"], int)
        self.assertIsInstance(result["予備"], int)


if __name__ == "__main__":
    unittest.main()
