# sampling_plan_count（U4808）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"抜き取り数の切り上げ、一以上の規則、拒否する入力を試験する"}}
import unittest

from sampling_plan_count import sampling_plan_count


class SamplingPlanCountTest(unittest.TestCase):
    # {"責務":{"SamplingPlanCountTest":"sampling_plan_count の計算結果と拒否する入力を試験する"}}

    # 試験名: ロットに割合を掛けて切り上げる
    def test_rounds_up_product(self):
        # 101 個の 10％は 10.1 で、切り上げると 11
        self.assertEqual(sampling_plan_count(101, 10), 11)
        # 100 個の 10％は 10 ちょうどで、切り上げても 10
        self.assertEqual(sampling_plan_count(100, 10), 10)

    # 試験名: 割合が 0 でもロットが 1 以上なら一つ検査する
    def test_at_least_one_when_lot_positive(self):
        self.assertEqual(sampling_plan_count(50, 0), 1)

    # 試験名: ロットが 0 の時は 0 を返す
    def test_zero_lot_returns_zero(self):
        self.assertEqual(sampling_plan_count(0, 50), 0)

    # 試験名: 割合が 0〜100 の外なら拒否する
    def test_rejects_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            sampling_plan_count(10, -0.1)
        with self.assertRaises(ValueError):
            sampling_plan_count(10, 100.01)

    # 試験名: ロットが負、小数、または bool なら拒否する
    def test_rejects_bad_lot(self):
        with self.assertRaises(ValueError):
            sampling_plan_count(-1, 10)
        with self.assertRaises(ValueError):
            sampling_plan_count(10.5, 10)
        with self.assertRaises(ValueError):
            sampling_plan_count(True, 10)
