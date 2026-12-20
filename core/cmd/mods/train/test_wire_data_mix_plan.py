"""wire_data_mix_plan の配信 op（run・OP_NAME）の試験です。"""

import unittest

from wire_data_mix_plan import OP_NAME, run


class WireDataMixPlanTest(unittest.TestCase):
    """配信 op の正常系・必須キーの欠落・dict でない入力を確かめる試験です。"""

    # 正常系: 重みに比例した件数が dict で返り、合計が total と一致することを確かめる
    def test_run_returns_allocation_matching_total(self):
        result = run({"weights": {"a": 1, "b": 1, "c": 2}, "total": 8})
        self.assertEqual(result, {"allocation": {"a": 2, "b": 2, "c": 4}})
        self.assertEqual(sum(result["allocation"].values()), 8)

    # 正常系: 最大剰余法で端数が配られることを確かめる
    def test_run_distributes_remainder_by_largest_remainder(self):
        result = run({"weights": {"x": 1, "y": 1, "z": 1}, "total": 10})
        counts = result["allocation"]
        self.assertEqual(sum(counts.values()), 10)
        self.assertEqual(sorted(counts.values()), [3, 3, 4])

    # 正常系: op の名前が規定の値であることを確かめる
    def test_op_name_is_fixed(self):
        self.assertEqual(OP_NAME, "utility_data_mix_plan_op")

    # 必須キーの欠落: weights が無ければ ValueError になることを確かめる
    def test_missing_weights_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run({"total": 5})
        self.assertIn("weights", str(ctx.exception))

    # 必須キーの欠落: total が無ければ ValueError になることを確かめる
    def test_missing_total_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run({"weights": {"a": 1}})
        self.assertIn("total", str(ctx.exception))

    # 必須キーの欠落: 空の dict は両方の欠落として ValueError になることを確かめる
    def test_empty_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # dict でない入力: list や文字列は TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        for bad in (None, [1, 2], "weights,total", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 下位関数の例外の伝播: 値の誤りは plan_data_mix の ValueError がそのまま出ることを確かめる
    def test_negative_total_propagates_value_error(self):
        with self.assertRaises(ValueError):
            run({"weights": {"a": 1}, "total": -1})


if __name__ == "__main__":
    unittest.main()
