# Issue #155 の容量再利用計画（issue155_reuse）の試験。保持・廃棄・再利用・不足数・入力の検証を確かめる。

import copy
import unittest

import issue155_reuse
from issue155_reuse import capacity_total, plan_reuse, reuse_targets


# {"責務":"試験用の容量ユニットを作る","処理":["id・能力名・使用回数を dict にまとめる"],"引数":{"uid":"ユニットの id","ability":"能力名","used":"使用回数"},"戻り値":"容量ユニットの dict","副作用":"なし","エラー":"なし"}
def u(uid, ability, used):
    return {"id": uid, "ability": ability, "used": used}


class PlanReuseTest(unittest.TestCase):
    # 使用回数の多いユニットを、能力ごとの保持として残すことを確かめる
    def test_keep_top_used_per_ability(self):
        units = [u("a1", "A", 5), u("a2", "A", 3), u("a3", "A", 1)]
        plan = plan_reuse(units, {"A": 3})
        self.assertEqual(plan["keep"], ["a1"])

    # keep_min を 2 にすると、上位 2 件が保持されることを確かめる
    def test_keep_min_two_keeps_two(self):
        units = [u("a1", "A", 5), u("a2", "A", 3), u("a3", "A", 1)]
        plan = plan_reuse(units, {"A": 3}, keep_min=2)
        self.assertEqual(plan["keep"], ["a1", "a2"])
        self.assertEqual(plan["retire"], ["a3"])

    # 必要数を超えた分のうち、保持より後ろの低い使用回数が廃棄されることを確かめる
    def test_retire_surplus(self):
        units = [u("a1", "A", 5), u("a2", "A", 4), u("a3", "A", 3),
                 u("a4", "A", 2), u("a5", "A", 1)]
        plan = plan_reuse(units, {"A": 2})
        self.assertEqual(plan["keep"], ["a1"])
        self.assertEqual(plan["reuse"], ["a2", "a3", "a4"])
        self.assertEqual(plan["retire"], ["a5"])

    # 必要数を超えた件数が再利用の候補になることを確かめる
    def test_reuse_for_shortage(self):
        units = [u("a1", "A", 3), u("a2", "A", 2), u("a3", "A", 1)]
        plan = plan_reuse(units, {"A": 1})
        self.assertEqual(plan["reuse"], ["a2", "a3"])
        self.assertEqual(plan["retire"], [])

    # need に無い能力は必要数 0 とみなし、保持以外が再利用されることを確かめる
    def test_ability_absent_from_need_needs_zero(self):
        units = [u("b1", "B", 2), u("b2", "B", 1)]
        plan = plan_reuse(units, {})
        self.assertEqual(plan["keep"], ["b1"])
        self.assertEqual(plan["reuse"], ["b2"])
        self.assertEqual(plan["retire"], [])

    # 使用回数が同じ時は id の昇順で保持を決めることを確かめる
    def test_ties_broken_by_id(self):
        units = [u("x", "A", 2), u("a", "A", 2), u("m", "A", 2)]
        plan = plan_reuse(units, {})
        self.assertEqual(plan["keep"], ["a"])
        self.assertEqual(plan["reuse"], ["m", "x"])

    # 入力の並びが変わっても、結果が同じになることを確かめる
    def test_deterministic_regardless_of_input_order(self):
        units = [u("a1", "A", 5), u("a2", "A", 3), u("b1", "B", 4), u("b2", "B", 1)]
        need = {"A": 1, "B": 1}
        first = plan_reuse(units, need)
        second = plan_reuse(list(reversed(units)), need)
        self.assertEqual(first, second)

    # keep_min が 0 の時は、どのユニットも保持されないことを確かめる
    def test_keep_min_zero_keeps_nothing(self):
        units = [u("a1", "A", 3), u("a2", "A", 1)]
        plan = plan_reuse(units, {}, keep_min=0)
        self.assertEqual(plan["keep"], [])
        self.assertEqual(plan["reuse"], ["a1", "a2"])

    # keep_min が件数より大きい時は、全件が保持されることを確かめる
    def test_keep_min_larger_than_count(self):
        units = [u("a1", "A", 1)]
        plan = plan_reuse(units, {"A": 0}, keep_min=3)
        self.assertEqual(plan, {"keep": ["a1"], "reuse": [], "retire": []})

    # ユニットが無い時は、すべての一覧が空になることを確かめる
    def test_empty_units(self):
        plan = plan_reuse([], {})
        self.assertEqual(plan, {"keep": [], "reuse": [], "retire": []})

    # 複数の能力の結果が、能力ごとに正しく分かれることを確かめる
    def test_multiple_abilities(self):
        units = [u("a1", "A", 1), u("b1", "B", 4), u("b2", "B", 2)]
        plan = plan_reuse(units, {"A": 1, "B": 1})
        self.assertEqual(sorted(plan["keep"]), ["a1", "b1"])
        self.assertEqual(plan["reuse"], ["b2"])
        self.assertEqual(plan["retire"], [])

    # 入力の一覧が書き換えられないことを確かめる
    def test_input_not_mutated(self):
        units = [u("a1", "A", 3), u("a2", "A", 1)]
        original = copy.deepcopy(units)
        plan_reuse(units, {"A": 1})
        self.assertEqual(units, original)


class ReuseTargetsTest(unittest.TestCase):
    # ユニットが無い時は、必要数の全部が不足として返ることを確かめる
    def test_missing_when_no_units(self):
        plan = plan_reuse([], {"A": 2})
        self.assertEqual(reuse_targets(plan, {"A": 2}, []), {"A": 2})

    # 再利用ユニットが不足の能力へ割り当てられ、不足が消えることを確かめる
    def test_missing_filled_by_reuse(self):
        units = [u("a1", "A", 3), u("a2", "A", 2), u("a3", "A", 1)]
        need = {"A": 1, "B": 2}
        plan = plan_reuse(units, need)
        self.assertEqual(reuse_targets(plan, need, units), {"A": 0, "B": 0})

    # 再利用ユニットが足りない時は、残りの不足数が返ることを確かめる
    def test_missing_partial_reuse(self):
        units = [u("a1", "A", 3), u("a2", "A", 2), u("a3", "A", 1)]
        need = {"B": 3}
        plan = plan_reuse(units, need)
        self.assertEqual(reuse_targets(plan, need, units), {"B": 1})

    # 割り当ては能力名の昇順で行われることを確かめる
    def test_assignment_in_ability_name_order(self):
        units = [u("a1", "A", 5), u("a2", "A", 4)]
        need = {"Z": 1, "Y": 1}
        plan = plan_reuse(units, need)
        self.assertEqual(reuse_targets(plan, need, units), {"Y": 0, "Z": 1})

    # 同じ能力のユニットは、その能力の不足へ戻さないことを確かめる
    def test_same_ability_reuse_not_assigned_back(self):
        units = [u("a1", "A", 5), u("a2", "A", 4), u("a3", "A", 3),
                 u("a4", "A", 2), u("a5", "A", 1)]
        need = {"A": 2}
        plan = plan_reuse(units, need)
        self.assertEqual(reuse_targets(plan, need, units), {"A": 1})

    # 必要数が保持数以下の時は、不足が 0 になることを確かめる
    def test_missing_zero_when_kept_enough(self):
        units = [u("a1", "A", 3)]
        need = {"A": 1}
        plan = plan_reuse(units, need)
        self.assertEqual(reuse_targets(plan, need, units), {"A": 0})

    # 計画に units に無い id が含まれる時は、ValueError になることを確かめる
    def test_unknown_id_in_plan_rejected(self):
        plan = {"keep": [], "reuse": ["zz"], "retire": []}
        with self.assertRaises(ValueError):
            reuse_targets(plan, {}, [u("a1", "A", 1)])

    # 計画に必要な項目が無い時は、ValueError になることを確かめる
    def test_plan_missing_key_rejected(self):
        with self.assertRaises(ValueError):
            reuse_targets({"keep": [], "reuse": []}, {}, [])

    # 計画が dict でない時は、ValueError になることを確かめる
    def test_plan_not_dict_rejected(self):
        with self.assertRaises(ValueError):
            reuse_targets([], {}, [])


class CapacityTotalTest(unittest.TestCase):
    # 使用量の合計が正しく返ることを確かめる
    def test_sum_of_used(self):
        self.assertEqual(capacity_total([u("a", "A", 2), u("b", "B", 5), u("c", "C", 0)]), 7)

    # ユニットが無い時は 0 になることを確かめる
    def test_empty_is_zero(self):
        self.assertEqual(capacity_total([]), 0)


class ValidationTest(unittest.TestCase):
    # 一覧が list でない時は、ValueError になることを確かめる
    def test_units_not_list(self):
        with self.assertRaises(ValueError):
            plan_reuse({"id": "a"}, {})

    # 要素が dict でない時は、ValueError になることを確かめる
    def test_unit_not_dict(self):
        with self.assertRaises(ValueError):
            plan_reuse(["a1"], {})

    # used が負の時は、ValueError になることを確かめる
    def test_negative_used(self):
        with self.assertRaises(ValueError):
            plan_reuse([u("a1", "A", -1)], {})

    # used が bool の時は、ValueError になることを確かめる
    def test_bool_used_rejected(self):
        with self.assertRaises(ValueError):
            capacity_total([u("a1", "A", True)])

    # id が重複する時は、ValueError になることを確かめる
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            plan_reuse([u("a1", "A", 1), u("a1", "B", 2)], {})

    # id が無い時は、ValueError になることを確かめる
    def test_missing_id(self):
        with self.assertRaises(ValueError):
            plan_reuse([{"ability": "A", "used": 1}], {})

    # ability が str でない時は、ValueError になることを確かめる
    def test_ability_not_str(self):
        with self.assertRaises(ValueError):
            plan_reuse([u("a1", 3, 1)], {})

    # need の値が負の時は、ValueError になることを確かめる
    def test_negative_need(self):
        with self.assertRaises(ValueError):
            plan_reuse([], {"A": -1})

    # need が dict でない時は、ValueError になることを確かめる
    def test_need_not_dict(self):
        with self.assertRaises(ValueError):
            plan_reuse([], [1])

    # need の値が float の時は、ValueError になることを確かめる
    def test_need_float_rejected(self):
        with self.assertRaises(ValueError):
            plan_reuse([], {"A": 1.0})

    # keep_min が負の時は、ValueError になることを確かめる
    def test_negative_keep_min(self):
        with self.assertRaises(ValueError):
            plan_reuse([], {}, keep_min=-1)

    # keep_min が bool の時は、ValueError になることを確かめる
    def test_bool_keep_min_rejected(self):
        with self.assertRaises(ValueError):
            plan_reuse([], {}, keep_min=True)


if __name__ == "__main__":
    unittest.main()
