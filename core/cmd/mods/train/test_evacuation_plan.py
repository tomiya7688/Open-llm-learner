#!/usr/bin/env python3
# plan_evacuation（E07）の試験。足りる・足りない・最新を残す・空・不正入力を確かめる。
# {"責務":{"module":"evacuation_plan.plan_evacuation の計画を確かめる"},
#  "処理":["足りる時は必要な分だけ古い順に選ぶ","足りない時は enough を偽にして選べるものを全て選ぶ","最新 1 件は必ず残す","空と不正入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"外部":"なし"}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evacuation_plan as ep  # noqa: E402


# {"責務":{"gen":"試験用の世代の辞書を作る"},"引数":{"name":"名前","step":"反復数","size":"バイト数"},"戻り値":{"dict":"{name, step, bytes}"}}
def gen(name, step, size):
    return {"name": name, "step": step, "bytes": size}


# {"責務":{"PlanEvacuationTest":"plan_evacuation の計画の振る舞いを確かめる"}}
class PlanEvacuationTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"三つの世代の標準の一覧を用意する（古い順に 100・200・300 バイト）"}}
        self.gens = [gen("a", 1, 100), gen("b", 2, 200), gen("c", 3, 300)]

    def test_enough_moves_only_oldest_needed(self):
        # {"責務":{"test_enough_moves_only_oldest_needed":"空き 0 で 250 必要なら、古い a と b（合計 300）だけ移す"}}
        plan = ep.plan_evacuation(self.gens, 0, 250)
        self.assertEqual(plan, {"move": ["a", "b"], "enough": True})

    def test_enough_with_free_space_moves_nothing(self):
        # {"責務":{"test_enough_with_free_space_moves_nothing":"空きが必要量以上なら何も移さない"}}
        plan = ep.plan_evacuation(self.gens, 500, 400)
        self.assertEqual(plan, {"move": [], "enough": True})

    def test_exact_amount_is_enough(self):
        # {"責務":{"test_exact_amount_is_enough":"ちょうど必要量に届けば足りると判定する"}}
        plan = ep.plan_evacuation(self.gens, 0, 300)
        self.assertEqual(plan, {"move": ["a", "b"], "enough": True})
        plan = ep.plan_evacuation(self.gens, 100, 200)
        self.assertEqual(plan, {"move": ["a"], "enough": True})

    def test_not_enough_moves_all_candidates(self):
        # {"責務":{"test_not_enough_moves_all_candidates":"移せるもの（最新以外）を全て移しても足りなければ enough を偽にする"}}
        plan = ep.plan_evacuation(self.gens, 0, 1000)
        self.assertEqual(plan, {"move": ["a", "b"], "enough": False})

    def test_latest_is_never_moved(self):
        # {"責務":{"test_latest_is_never_moved":"必要量が大きくても、最新 c は move に入らない"}}
        plan = ep.plan_evacuation(self.gens, 0, 10**12)
        self.assertNotIn("c", plan["move"])
        self.assertFalse(plan["enough"])

    def test_single_generation_is_kept(self):
        # {"責務":{"test_single_generation_is_kept":"世代が 1 件なら、足りなくても移さない"}}
        plan = ep.plan_evacuation([gen("only", 5, 100)], 0, 50)
        self.assertEqual(plan, {"move": [], "enough": False})

    def test_order_is_by_step_not_input_order(self):
        # {"責務":{"test_order_is_by_step_not_input_order":"入力の順が逆でも、step の古い順に選び、最新を残す"}}
        reversed_gens = list(reversed(self.gens))
        plan = ep.plan_evacuation(reversed_gens, 0, 250)
        self.assertEqual(plan, {"move": ["a", "b"], "enough": True})

    def test_empty_generations(self):
        # {"責務":{"test_empty_generations":"世代が空なら move は空で、enough は空き・必要量の比較になる"}}
        self.assertEqual(ep.plan_evacuation([], 10, 5), {"move": [], "enough": True})
        self.assertEqual(ep.plan_evacuation([], 4, 5), {"move": [], "enough": False})

    def test_zero_need_is_always_enough(self):
        # {"責務":{"test_zero_need_is_always_enough":"必要量 0 なら何も移さず足りると判定する"}}
        self.assertEqual(ep.plan_evacuation(self.gens, 0, 0), {"move": [], "enough": True})

    def test_invalid_inputs_raise(self):
        # {"責務":{"test_invalid_inputs_raise":"型・値・重複の不正は ValueError にする"}}
        bad_cases = [
            (None, 0, 0),
            ([1], 0, 0),
            ([{"name": "", "step": 1, "bytes": 1}], 0, 0),
            ([{"name": "x", "step": True, "bytes": 1}], 0, 0),
            ([{"name": "x", "step": 1, "bytes": -1}], 0, 0),
            ([{"name": "x", "step": 1, "bytes": 1.5}], 0, 0),
            ([gen("x", 1, 1), gen("x", 2, 1)], 0, 0),
            (self.gens, True, 0),
            (self.gens, -1, 0),
            (self.gens, 0, "10"),
            (self.gens, 0, -5),
        ]
        for generations, free, need in bad_cases:
            with self.subTest(generations=generations, free=free, need=need):
                with self.assertRaises(ValueError):
                    ep.plan_evacuation(generations, free, need)


if __name__ == "__main__":
    unittest.main()
