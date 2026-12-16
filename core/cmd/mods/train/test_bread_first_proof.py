# bread_first_proof（U5201）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"食パンの一次発酵時間の計算と、範囲外の入力の拒否を試験する"}}
import unittest

from bread_first_proof import bread_first_proof


class BreadFirstProofTest(unittest.TestCase):
    # {"責務":{"BreadFirstProofTest":"bread_first_proof の計算結果と拒否する入力を試験する"}}

    # 試験名: 基準の 60 分を室温と生地の重さの規則で求める
    def test_computes_base_halving_and_dough_addition(self):
        # 室温 25 度、生地 500 グラムは基準の 60 分
        self.assertEqual(bread_first_proof(25, 500), 60.0)
        # 室温 27 度（2 度上がる）は半分の 30 分
        self.assertEqual(bread_first_proof(27, 500), 30.0)
        # 室温 31 度（6 度上がる）は 3 回半分で 7.5 分
        self.assertEqual(bread_first_proof(31, 500), 7.5)
        # 生地 600 グラムは超過 100 グラム分の 1 分を足す
        self.assertEqual(bread_first_proof(25, 600), 61.0)

    # 試験名: 室温が 25 度以下では半分にせず、結果は小数第 1 位に丸める
    def test_no_halving_at_or_below_base_and_rounds(self):
        # 室温 23 度は半分にしない
        self.assertEqual(bread_first_proof(23, 500), 60.0)
        # 室温 26 度は 2 度未満の上昇のため 60 * 0.5^0.5 = 42.43... を小数第 1 位に丸めて 42.4
        self.assertEqual(bread_first_proof(26, 500), 42.4)

    # 試験名: 範囲外や数でない入力は ValueError で拒否する
    def test_rejects_out_of_range_or_invalid_input(self):
        with self.assertRaises(ValueError):
            bread_first_proof(-1, 500)
        with self.assertRaises(ValueError):
            bread_first_proof(50, 500)
        with self.assertRaises(ValueError):
            bread_first_proof(25, 0)
        with self.assertRaises(ValueError):
            bread_first_proof(25, 6000)
        with self.assertRaises(ValueError):
            bread_first_proof(True, 500)
        with self.assertRaises(ValueError):
            bread_first_proof("25", 500)
        with self.assertRaises(ValueError):
            bread_first_proof(float("nan"), 500)

    # 試験名: 結果は分を表す float で返す
    def test_result_is_float_minutes(self):
        result = bread_first_proof(25, 500)
        # 単位は分の float で、表示の桁は小数第 1 位まで
        self.assertIsInstance(result, float)
        self.assertEqual(result, round(result, 1))


if __name__ == "__main__":
    unittest.main()
