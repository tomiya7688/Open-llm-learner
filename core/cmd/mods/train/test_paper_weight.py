# paper_weight（U4611）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"紙の重さの計算と拒否する入力を試験する"}}
import unittest

from paper_weight import paper_weight_g


class PaperWeightTest(unittest.TestCase):
    # {"責務":{"PaperWeightTest":"paper_weight_g の計算結果と拒否する入力を試験する"}}

    # 試験名: 縦と横を平方メートルに直し、坪量と枚数を掛ける
    def test_converts_cm_to_square_meters_and_multiplies(self):
        # A4 の一枚（21 cm × 29.7 cm、坪量 80）は約 5.0 g、十枚なら約 49.9 g
        self.assertEqual(paper_weight_g(80, 21, 29.7, 1), 5.0)
        self.assertEqual(paper_weight_g(80, 21, 29.7, 10), 49.9)
        # 一平方メートルの紙は、坪量と同じ重さになる
        self.assertEqual(paper_weight_g(70, 100, 100, 1), 70.0)

    # 枚数が 0 以下の時は拒否する
    def test_rejects_zero_or_negative_count(self):
        with self.assertRaises(ValueError):
            paper_weight_g(80, 21, 29.7, 0)
        with self.assertRaises(ValueError):
            paper_weight_g(80, 21, 29.7, -1)

    # 数値でない値、0 以下の寸法、整数でない枚数は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            paper_weight_g("80", 21, 29.7, 1)
        with self.assertRaises(ValueError):
            paper_weight_g(80, 0, 29.7, 1)
        with self.assertRaises(ValueError):
            paper_weight_g(80, 21, -1, 1)
        with self.assertRaises(ValueError):
            paper_weight_g(80, 21, 29.7, 1.5)
        with self.assertRaises(ValueError):
            paper_weight_g(80, 21, 29.7, True)
