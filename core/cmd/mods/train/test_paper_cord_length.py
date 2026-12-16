# paper_cord_length（U5025）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"紙ひもの必要な長さを求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from paper_cord_length import paper_cord_length


class PaperCordLengthTest(unittest.TestCase):
    # {"責務":{"PaperCordLengthTest":"paper_cord_length の計算結果、丸め、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 箱の周りの寸法に結び一回の長さを結び数だけ足す計算を代表的な値で確かめる
    def test_formula_with_typical_values(self):
        # 周り 50 cm、結び 2 回（既定の 10 cm）なら 70.0 cm
        self.assertEqual(paper_cord_length(50, 2), 70.0)
        # 周り 40 cm、結び 0 回なら周りの寸法そのもの
        self.assertEqual(paper_cord_length(40, 0), 40.0)
        # 結び一回の長さを指定すると、その長さで計算する
        self.assertEqual(paper_cord_length(30, 3, knot_length_cm=5), 45.0)

    # 試験名: 結果は小数第一位に四捨五入して返す
    def test_rounds_to_one_decimal(self):
        # 周り 12.34 cm、結び 1 回（10 cm）なら 22.34 は 22.3
        self.assertEqual(paper_cord_length(12.34, 1), 22.3)
        # 周り 12.35 cm、結び 1 回なら 22.35 は四捨五入で 22.4
        self.assertEqual(paper_cord_length(12.35, 1), 22.4)

    # 試験名: 周りの寸法が 0 以下、結び数が負、結び一回の長さが負の入力は ValueError にする
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            paper_cord_length(0, 2)
        with self.assertRaises(ValueError):
            paper_cord_length(-50, 2)
        with self.assertRaises(ValueError):
            paper_cord_length(50, -1)
        with self.assertRaises(ValueError):
            paper_cord_length(50, 2, knot_length_cm=-1)

    # 試験名: 数値でない、整数でない、有限でない入力は ValueError にする
    def test_rejects_non_numeric_or_non_finite(self):
        with self.assertRaises(ValueError):
            paper_cord_length("50", 2)
        with self.assertRaises(ValueError):
            paper_cord_length(50, 2.5)
        with self.assertRaises(ValueError):
            paper_cord_length(True, 2)
        with self.assertRaises(ValueError):
            paper_cord_length(float("inf"), 2)

    # 試験名: 結果は float で、単位（センチメートル）の数値だけを返す
    def test_result_is_float_centimeters(self):
        self.assertIsInstance(paper_cord_length(50, 2), float)


if __name__ == "__main__":
    unittest.main()
