# meat_yield_rate（U4809）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"歩留まりの計算、丸め、拒否する入力を試験する"}}
import unittest

from meat_yield_rate import meat_yield_rate


class MeatYieldRateTest(unittest.TestCase):
    # {"責務":{"MeatYieldRateTest":"meat_yield_rate の計算結果と拒否する入力を試験する"}}

    # 試験名: 整形後を仕込み前で割り、百を掛けて小数第一位に丸める
    def test_computes_and_rounds_to_one_decimal(self):
        # 1000 g から 800 g は 80.0％
        self.assertEqual(meat_yield_rate(1000, 800), 80.0)
        # 300 g から 100 g は 33.333…％で、小数第一位は 33.3
        self.assertEqual(meat_yield_rate(300, 100), 33.3)

    # 試験名: 整形後が仕込み前より重い時は拒否する
    def test_rejects_after_heavier_than_before(self):
        with self.assertRaises(ValueError):
            meat_yield_rate(1000, 1001)

    # 試験名: 仕込み前が 0 以下なら拒否する
    def test_rejects_non_positive_before(self):
        with self.assertRaises(ValueError):
            meat_yield_rate(0, 0)
        with self.assertRaises(ValueError):
            meat_yield_rate(-5, 1)

    # 試験名: 整形後が負なら拒否し、同じ重さは 100.0％ になる
    def test_rejects_negative_after_and_accepts_equal(self):
        with self.assertRaises(ValueError):
            meat_yield_rate(1000, -1)
        self.assertEqual(meat_yield_rate(500, 500), 100.0)

    # 試験名: 数値でない入力は拒否する
    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            meat_yield_rate("1000", 800)
        with self.assertRaises(ValueError):
            meat_yield_rate(1000, True)
