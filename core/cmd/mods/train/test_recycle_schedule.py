# recycle_schedule.plan_recycle の試験（Issue #89）。標準ライブラリの unittest のみを使う。
import unittest

import recycle_schedule


class PlanRecycleTest(unittest.TestCase):
    # 試験の前に、三つの単位を持つ標準の入力を用意する。
    def setUp(self):
        self.units = [
            {"name": "a", "params": 500, "usage": 0.9},
            {"name": "b", "params": 300, "usage": 0.1},
            {"name": "c", "params": 200, "usage": 0.5},
        ]

    # 予算以内なら何も再利用せず、合計をそのまま返すことを確かめる。
    def test_within_budget_recycles_nothing(self):
        plan = recycle_schedule.plan_recycle(self.units, 1000, 1)
        self.assertEqual(plan["rounds"][0]["recycle"], [])
        self.assertEqual(plan["rounds"][0]["params_after"], 1000)
        self.assertTrue(plan["within_budget"])

    # 合計が予算を超える時、使用率の低い単位から取り除くことを確かめる。
    def test_least_used_units_are_recycled_first(self):
        plan = recycle_schedule.plan_recycle(self.units, 700, 1)
        self.assertEqual(plan["rounds"][0]["recycle"], ["b"])
        self.assertEqual(plan["rounds"][0]["kept"], ["c", "a"])
        self.assertEqual(plan["rounds"][0]["params_after"], 700)
        self.assertTrue(plan["within_budget"])

    # 取り除く単位が複数必要な時、必要なだけ順に取り除くことを確かめる。
    def test_several_units_recycled_until_fit(self):
        plan = recycle_schedule.plan_recycle(self.units, 600, 1)
        self.assertEqual(plan["rounds"][0]["recycle"], ["b", "c"])
        self.assertEqual(plan["rounds"][0]["kept"], ["a"])
        self.assertEqual(plan["rounds"][0]["params_after"], 500)
        self.assertTrue(plan["within_budget"])

    # 予算がどの単位の合計よりも小さい時は、すべて取り除かれて 0 になることを確かめる。
    def test_all_units_recycled_when_budget_is_small(self):
        plan = recycle_schedule.plan_recycle(self.units, 400, 1)
        self.assertEqual(plan["rounds"][0]["recycle"], ["b", "c", "a"])
        self.assertEqual(plan["rounds"][0]["kept"], [])
        self.assertEqual(plan["rounds"][0]["params_after"], 0)
        self.assertEqual(plan["oversized"], ["a"])
        self.assertFalse(plan["within_budget"])

    # 使用率が同じ単位は名前順に並ぶことを確かめる。
    def test_ties_broken_by_name(self):
        units = [
            {"name": "z", "params": 100, "usage": 0.2},
            {"name": "m", "params": 100, "usage": 0.2},
            {"name": "k", "params": 100, "usage": 0.2},
        ]
        plan = recycle_schedule.plan_recycle(units, 200, 1)
        self.assertEqual(plan["rounds"][0]["recycle"], ["k"])

    # 予算 0 では全部が取り除かれ、予算を超える単位（params が 0 より大きい単位）は oversized に入り within_budget は偽になることを確かめる。
    def test_budget_zero_recycles_all_and_flags_oversized(self):
        plan = recycle_schedule.plan_recycle(self.units, 0, 1)
        self.assertEqual(sorted(plan["rounds"][0]["recycle"]), ["a", "b", "c"])
        self.assertEqual(plan["rounds"][0]["params_after"], 0)
        expected = sorted(u["name"] for u in self.units if u["params"] > 0)
        self.assertEqual(plan["oversized"], expected)
        self.assertEqual(plan["within_budget"], not expected)

    # 一つの単位が予算を単独で超えると within_budget は偽になり、その名前が oversized に入ることを確かめる（以前は常に真だった）。
    def test_single_oversized_unit_makes_not_within(self):
        units = [{"name": "big", "params": 100, "usage": 0.9}, {"name": "small", "params": 1, "usage": 0.1}]
        plan = recycle_schedule.plan_recycle(units, 10, 1)
        self.assertEqual(plan["oversized"], ["big"])
        self.assertFalse(plan["within_budget"])

    # 予算ちょうどの単位は超えないので、oversized は空で within_budget は真になることを確かめる。
    def test_unit_equal_to_budget_is_within(self):
        units = [{"name": "exact", "params": 10, "usage": 0.5}]
        plan = recycle_schedule.plan_recycle(units, 10, 1)
        self.assertEqual(plan["oversized"], [])
        self.assertTrue(plan["within_budget"])

    # 空の単位の列では何も起きず、予算以内と判定されることを確かめる。
    def test_empty_units_is_within_budget(self):
        plan = recycle_schedule.plan_recycle([], 10, 2)
        self.assertEqual(len(plan["rounds"]), 2)
        self.assertTrue(plan["within_budget"])

    # 複数ラウンドでは、前のラウンドで残った単位だけを次の入力にすることを確かめる。
    def test_rounds_carry_kept_units_forward(self):
        plan = recycle_schedule.plan_recycle(self.units, 600, 2)
        self.assertEqual(plan["rounds"][0]["recycle"], ["b", "c"])
        self.assertEqual(plan["rounds"][1]["recycle"], [])
        self.assertEqual(plan["rounds"][1]["kept"], ["a"])
        self.assertEqual(plan["rounds"][1]["params_after"], 500)
        self.assertEqual([r["round"] for r in plan["rounds"]], [1, 2])

    # 再利用された単位が後のラウンドで二度選ばれないことを確かめる。
    def test_recycled_unit_not_recycled_again(self):
        plan = recycle_schedule.plan_recycle(self.units, 100, 3)
        all_recycled = [n for r in plan["rounds"] for n in r["recycle"]]
        self.assertEqual(len(all_recycled), len(set(all_recycled)))

    # 入力の単位の辞書を書き換えないことを確かめる。
    def test_input_not_mutated(self):
        before = [dict(u) for u in self.units]
        recycle_schedule.plan_recycle(self.units, 400, 1)
        self.assertEqual(self.units, before)

    # 名前が重複する時は ValueError（日本語）になることを確かめる。
    def test_duplicate_names_raise(self):
        units = [
            {"name": "a", "params": 1, "usage": 0.1},
            {"name": "a", "params": 2, "usage": 0.2},
        ]
        with self.assertRaisesRegex(ValueError, "重複"):
            recycle_schedule.plan_recycle(units, 1, 1)

    # units が列でない時は ValueError になることを確かめる。
    def test_units_not_list_raises(self):
        with self.assertRaises(ValueError):
            recycle_schedule.plan_recycle({"name": "a"}, 1, 1)

    # 単位が辞書でない時は ValueError になることを確かめる。
    def test_unit_not_dict_raises(self):
        with self.assertRaises(ValueError):
            recycle_schedule.plan_recycle(["a"], 1, 1)

    # 単位に必要な項目がない時は ValueError になることを確かめる。
    def test_missing_unit_key_raises(self):
        with self.assertRaises(ValueError):
            recycle_schedule.plan_recycle([{"name": "a", "params": 1}], 1, 1)

    # params が負の数・小数・真偽値の時は ValueError になることを確かめる。
    def test_bad_params_raise(self):
        for bad in (-1, 1.5, True):
            with self.subTest(bad=bad):
                units = [{"name": "a", "params": bad, "usage": 0.5}]
                with self.assertRaises(ValueError):
                    recycle_schedule.plan_recycle(units, 1, 1)

    # usage が範囲外や真偽値の時は ValueError になることを確かめる。
    def test_bad_usage_raise(self):
        for bad in (1.5, -0.1, True, "0.5"):
            with self.subTest(bad=bad):
                units = [{"name": "a", "params": 1, "usage": bad}]
                with self.assertRaises(ValueError):
                    recycle_schedule.plan_recycle(units, 1, 1)

    # 予算が負の数や真偽値の時は ValueError になることを確かめる。
    def test_bad_budget_raises(self):
        for bad in (-1, 1.0, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    recycle_schedule.plan_recycle(self.units, bad, 1)

    # rounds が 0 以下の時は ValueError になることを確かめる。
    def test_bad_rounds_raise(self):
        for bad in (0, -2, 1.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    recycle_schedule.plan_recycle(self.units, 100, bad)

    # 名前が空文字列の時は ValueError になることを確かめる。
    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            recycle_schedule.plan_recycle([{"name": "", "params": 1, "usage": 0.1}], 1, 1)


if __name__ == "__main__":
    unittest.main()
