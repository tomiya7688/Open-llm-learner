# distill_schedule.stage_plan（Issue #142）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"段階蒸留の教師切替計画の境界と、拒否する入力を試験する"}}
import unittest

from distill_schedule import stage_plan


class StagePlanTest(unittest.TestCase):
    # {"責務":{"StagePlanTest":"stage_plan の区間計算と ValueError の条件を試験する"}}

    # 試験名: 正常系で段階の境界が総 step 数に揃う
    def test_boundaries_follow_ratios_and_end_at_total(self):
        # 100 step を 0.5 / 0.3 / 0.2 に分けると、境界は 50 と 80 になる
        plan = stage_plan(100, [("A", 0.5), ("B", 0.3), ("C", 0.2)])
        self.assertEqual(plan, [("A", 0, 50), ("B", 50, 80), ("C", 80, 100)])
        for _, start, end in plan:
            self.assertIsInstance(start, int)
            self.assertIsInstance(end, int)

    # 試験名: 段階は連続し、先頭は 0 から始まる
    def test_stages_are_contiguous(self):
        # 前の段階の終了が次の段階の開始と一致する
        plan = stage_plan(1000, [("T1", 0.25), ("T2", 0.25), ("T3", 0.5)])
        self.assertEqual(plan[0][1], 0)
        for previous, current in zip(plan, plan[1:]):
            self.assertEqual(previous[2], current[1])
        self.assertEqual(plan[-1][2], 1000)

    # 試験名: 割合が割り切れない時も四捨五入で境界が決まり、合計は総 step 数になる
    def test_rounding_keeps_total(self):
        # 10 step を 1/3 ずつに分けると、境界は 3 と 7 になり最後は 10 で終わる
        plan = stage_plan(10, [("A", 1 / 3), ("B", 1 / 3), ("C", 1 / 3)])
        self.assertEqual(plan, [("A", 0, 3), ("B", 3, 7), ("C", 7, 10)])

    # 試験名: 割合の合計が 1 でなければ ValueError
    def test_ratio_sum_not_one_raises(self):
        # 合計が 0.9 と 1.1 の場合はどちらも拒否する
        with self.assertRaises(ValueError):
            stage_plan(100, [("A", 0.5), ("B", 0.4)])
        with self.assertRaises(ValueError):
            stage_plan(100, [("A", 0.6), ("B", 0.5)])

    # 試験名: 空の stages は ValueError
    def test_empty_stages_raises(self):
        # 段階が一つもない計画は作れない
        with self.assertRaises(ValueError):
            stage_plan(100, [])

    # 試験名: total_steps が 0 なら ValueError
    def test_zero_total_steps_raises(self):
        # 総 step 数は 1 以上でなければならない
        with self.assertRaises(ValueError):
            stage_plan(0, [("A", 1.0)])

    # 試験名: 割合が 0 以下や 1 を超える場合は ValueError
    def test_out_of_range_ratio_raises(self):
        # 0 は含まれず、1 より大きい割合も拒否する
        with self.assertRaises(ValueError):
            stage_plan(100, [("A", 0.0), ("B", 1.0)])
        with self.assertRaises(ValueError):
            stage_plan(100, [("A", 1.5), ("B", -0.5)])


if __name__ == "__main__":
    unittest.main()
