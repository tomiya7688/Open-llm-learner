"""grad_accum_plan.plan_grad_accum の単体試験。"""

import unittest

from grad_accum_plan import plan_grad_accum


class PlanGradAccumTest(unittest.TestCase):
    # 正常: 割り切れる場合は積み上げ回数がそのまま商になり、実効バッチは目標と一致する。
    def test_exact_division(self):
        self.assertEqual(plan_grad_accum(4, 32), (8, 32))

    # 正常: 割り切れない場合は切り上げ、実効バッチは目標以上になる。
    def test_rounds_up_when_not_divisible(self):
        self.assertEqual(plan_grad_accum(3, 10), (4, 12))

    # 境界: micro と target が同じなら 1 回の積み上げ。
    def test_micro_equals_target(self):
        self.assertEqual(plan_grad_accum(7, 7), (1, 7))

    # 境界: micro が目標より大きい場合も 1 回の積み上げで、実効バッチは micro になる。
    def test_micro_larger_than_target(self):
        self.assertEqual(plan_grad_accum(10, 3), (1, 10))

    # 境界: 最小値 1 同士なら、そのまま 1 回。
    def test_minimum_values(self):
        self.assertEqual(plan_grad_accum(1, 1), (1, 1))

    # 正常: micro が 1 なら、積み上げ回数は目標と同じになる。
    def test_micro_one_accum_equals_target(self):
        self.assertEqual(plan_grad_accum(1, 5), (5, 5))

    # 正常: 大きな値でも整数演算のため誤差が出ず、切り上げが正しい。
    def test_large_values_are_exact(self):
        self.assertEqual(plan_grad_accum(3, 10**18 + 1), (333333333333333334, 1000000000000000002))

    # 不変: 戻り値の実効バッチは常に target 以上で、micro の倍数になる。
    def test_effective_is_multiple_of_micro_and_at_least_target(self):
        for micro in range(1, 9):
            for target in range(1, 40):
                accum, effective = plan_grad_accum(micro, target)
                self.assertEqual(effective, accum * micro)
                self.assertGreaterEqual(effective, target)
                self.assertLess(effective - target, micro)

    # エラー: 型が int でない場合は TypeError。
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            plan_grad_accum(2.0, 8)
        with self.assertRaises(TypeError):
            plan_grad_accum(2, "8")
        with self.assertRaises(TypeError):
            plan_grad_accum(None, 8)

    # エラー: bool は int の部分型だが、バッチの大きさとしては TypeError にする。
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            plan_grad_accum(True, 8)
        with self.assertRaises(TypeError):
            plan_grad_accum(2, False)

    # エラー: 1 未満は ValueError。0 と負数の両方を確かめる。
    def test_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            plan_grad_accum(0, 8)
        with self.assertRaises(ValueError):
            plan_grad_accum(2, 0)
        with self.assertRaises(ValueError):
            plan_grad_accum(-1, 8)
        with self.assertRaises(ValueError):
            plan_grad_accum(2, -4)


if __name__ == "__main__":
    unittest.main()
