# take_home_pay（U4707）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"手取りの概算の計算、千円未満の切り捨て、入力の検査を試験する"}}
import unittest

from take_home_pay import take_home_estimate


class TakeHomeEstimateTest(unittest.TestCase):
    # {"責務":{"TakeHomeEstimateTest":"take_home_estimate の計算結果と拒否する入力を試験する"}}

    # 試験名: 給与から控除の割合を引き、手取りの概算を千円未満で切り捨てる
    def test_subtracts_deduction_and_truncates_to_thousand(self):
        # 310000 円の 17 % 控除は 257300 円で、千円未満を切り捨てて 257000 円
        self.assertEqual(take_home_estimate(310000, 17), 257000)

    # 千円未満が無い時は、そのままの値になる
    def test_exact_thousands_are_kept(self):
        self.assertEqual(take_home_estimate(300000, 15), 255000)

    # 控除が 0 %なら給与の千円未満を切り捨てた額になる
    def test_zero_deduction_truncates_gross(self):
        self.assertEqual(take_home_estimate(250999, 0), 250000)

    # 控除が 100 %なら手取りは 0 円になる
    def test_full_deduction_gives_zero(self):
        self.assertEqual(take_home_estimate(300000, 100), 0)

    # 給与が 0 円なら手取りも 0 円になる
    def test_zero_pay_gives_zero(self):
        self.assertEqual(take_home_estimate(0, 20), 0)

    # 控除の割合が範囲の外、または整数でない時は拒否する
    def test_rejects_deduction_out_of_range_or_not_int(self):
        for bad in (-1, 101, True, 15.5, "15"):
            with self.assertRaises(ValueError):
                take_home_estimate(300000, bad)

    # 給与が負の数、または整数でない時は拒否する
    def test_rejects_negative_or_non_int_pay(self):
        for bad in (-1, True, 3000.0, "300000"):
            with self.assertRaises(ValueError):
                take_home_estimate(bad, 15)
