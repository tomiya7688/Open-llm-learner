# 予算からの Resolved Plan（budget_plan.py・U528）の試験。収まる・収まらない・代替案・種別の区別・入力の拒否を確かめる。
# {"責務":{"BudgetPlanTest":"見積もりの増え方、判定、代替案、推定・実測・保証の区別、拒否を確かめる"}}
import unittest

import budget_plan

MIB = 2**20
CFG = {"arch": "transformer", "d_model": 512, "n_layer": 8, "n_head": 8, "context": 256}


class BudgetPlanTest(unittest.TestCase):
    # {"責務":{"test_quantization_shrinks_inference_bytes":"水準を下げると推論の必要量が減る"}}
    def test_quantization_shrinks_inference_bytes(self):
        sizes = [budget_plan.inference_bytes(CFG, q) for q in ("fp32", "fp16", "int8", "q4_0")]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        with self.assertRaises(ValueError):
            budget_plan.inference_bytes(CFG, "nope")

    # {"責務":{"test_fits_has_no_alternatives_and_keeps_settings":"収まる時は代替案が空で、設定は変わらない"}}
    def test_fits_has_no_alternatives_and_keeps_settings(self):
        res = budget_plan.resolve_plan({"settings": CFG, "target": {"ram_bytes": 4096 * MIB}})
        self.assertTrue(res["plan"]["fits"])
        self.assertEqual(res["alternatives"], [])
        self.assertEqual(res["plan"]["settings"], CFG)

    # {"責務":{"test_too_small_budget_gives_alternatives":"収まらない時は理由と代替案が出て、設定は変わらない"}}
    def test_too_small_budget_gives_alternatives(self):
        need = budget_plan.inference_bytes(CFG, "fp32")
        res = budget_plan.resolve_plan({"settings": CFG, "target": {"ram_bytes": int(need * 0.5)}})
        self.assertFalse(res["plan"]["fits"])
        self.assertTrue(res["plan"]["reasons"])
        kinds = {a["kind"] for a in res["alternatives"]}
        self.assertIn("quantize", kinds)
        self.assertTrue(all(a["fits"] for a in res["alternatives"]))
        self.assertEqual(res["plan"]["settings"], CFG)

    # {"責務":{"test_kinds_are_distinguished":"概算は estimated、遅延は測った時だけ measured、保証は強制の宣言がある時だけ"}}
    def test_kinds_are_distinguished(self):
        res = budget_plan.resolve_plan({"settings": CFG, "target": {"ram_bytes": 4096 * MIB}})
        est = res["plan"]["estimate"]
        self.assertEqual(est["inference_bytes"]["kind"], "estimated")
        self.assertEqual(est["latency_ms"]["value"], "未測定")
        self.assertNotIn("limit_bytes", est)
        res = budget_plan.resolve_plan({"settings": CFG, "seconds_per_step": 0.05,
                                        "target": {"ram_bytes": 4096 * MIB, "first_response_ms": 10, "enforced": True}})
        est = res["plan"]["estimate"]
        self.assertEqual(est["latency_ms"]["kind"], "measured")
        self.assertEqual(est["limit_bytes"]["kind"], "guaranteed_limit")
        self.assertFalse(res["plan"]["fits"])  # 実測 50 ms は目標 10 ms を超える

    # {"責務":{"test_bad_input_is_refused":"負の値・型の誤りを拒否する"}}
    def test_bad_input_is_refused(self):
        for bad in ({"target": {"ram_bytes": -1}}, {"target": {"vram_bytes": "a"}}, {"target": []}, {"settings": []}):
            with self.assertRaises(ValueError):
                budget_plan.resolve_plan(bad)
        with self.assertRaises(ValueError):
            budget_plan.resolve_plan({"settings": CFG, "quant": "x"})


if __name__ == "__main__":
    unittest.main()
