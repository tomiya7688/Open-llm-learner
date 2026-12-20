"""data_mix_plan.plan_data_mix の試験（設計書 17.6 データ配分・R06）。"""

import math
import unittest

from data_mix_plan import plan_data_mix


class PlanDataMixTest(unittest.TestCase):
    # 合計が total に一致し、件数が int かつ 0 以上であることを確認する
    def test_sum_equals_total(self):
        for total in (0, 1, 7, 100, 999, 12345):
            for weights in (
                {"a": 1, "b": 1, "c": 1},
                {"a": 0.3, "b": 0.3, "c": 0.4},
                {"x": 5, "y": 2.5, "z": 0.1, "w": 17},
            ):
                counts = plan_data_mix(weights, total)
                self.assertEqual(sum(counts.values()), total)
                self.assertEqual(set(counts), set(weights))
                for value in counts.values():
                    self.assertIsInstance(value, int)
                    self.assertGreaterEqual(value, 0)

    # 割り切れる比率は重みどおりの件数になることを確認する
    def test_exact_ratio(self):
        self.assertEqual(
            plan_data_mix({"a": 0.5, "b": 0.3, "c": 0.2}, 1000),
            {"a": 500, "b": 300, "c": 200},
        )
        self.assertEqual(plan_data_mix({"a": 1, "b": 1}, 10), {"a": 5, "b": 5})

    # 割り切れない場合も理想値の床か天井に収まることを確認する
    def test_close_to_ideal(self):
        weights = {"a": 1, "b": 2, "c": 4}
        total = 100
        counts = plan_data_mix(weights, total)
        self.assertEqual(sum(counts.values()), total)
        for name, weight in weights.items():
            ideal = total * weight / 7
            self.assertLess(abs(counts[name] - ideal), 1.0)

    # 最大剰余法で余りが大きい名前に 1 件が配られることを確認する
    def test_largest_remainder(self):
        # 理想値 1/3, 1/3, 1/3 の剰余は同じなので名前の昇順で先頭に配る
        self.assertEqual(plan_data_mix({"c": 1, "a": 1, "b": 1}, 1), {"a": 1, "b": 0, "c": 0})
        # 理想値 1.5, 1.5 で剰余が同じ場合も昇順で決まる
        self.assertEqual(plan_data_mix({"b": 1, "a": 1}, 3), {"a": 2, "b": 1})
        # 剰余が大きい方（理想 2.6 の 0.6）に 1 件が入る
        self.assertEqual(plan_data_mix({"a": 0.26, "b": 0.74}, 10), {"a": 3, "b": 7})

    # 剰余も重みも同じなら名前の昇順で決まることを確認する
    def test_tie_by_name(self):
        self.assertEqual(plan_data_mix({"z": 1, "m": 1, "a": 1}, 2), {"a": 1, "m": 1, "z": 0})

    # 剰余が同じなら重みの大きい方が優先されることを確認する
    def test_tie_by_weight(self):
        # 理想値 0.5（a, 重み 1）と 1.5（b, 重み 3）は剰余が同じ 0.5 なので、重みの大きい b に 1 件入る
        self.assertEqual(plan_data_mix({"a": 1, "b": 3}, 2), {"a": 0, "b": 2})

    # 重みが 0 の名前は件数 0 で結果に含まれることを確認する
    def test_zero_weight_included(self):
        self.assertEqual(plan_data_mix({"a": 0, "b": 3}, 6), {"a": 0, "b": 6})
        self.assertEqual(plan_data_mix({"a": 0.0, "b": 1.0}, 0), {"a": 0, "b": 0})

    # 結果のキーが昇順になることを確認する
    def test_keys_sorted(self):
        result = plan_data_mix({"c": 1, "a": 2, "b": 3}, 60)
        self.assertEqual(list(result), ["a", "b", "c"])

    # 合計が 0 のとき ValueError になることを確認する
    def test_zero_sum_raises(self):
        with self.assertRaises(ValueError):
            plan_data_mix({"a": 0, "b": 0.0}, 10)
        with self.assertRaises(ValueError):
            plan_data_mix({}, 10)

    # 負・nan・無限大の重みが ValueError になることを確認する
    def test_invalid_weight_value_raises(self):
        for bad in (-1, -0.5, math.nan, math.inf, -math.inf):
            with self.subTest(weight=bad):
                with self.assertRaises(ValueError):
                    plan_data_mix({"a": bad, "b": 1}, 10)

    # 型違いの重みが TypeError になり、bool も拒否されることを確認する
    def test_invalid_weight_type_raises(self):
        for bad in ("1", None, [1], True, False):
            with self.subTest(weight=bad):
                with self.assertRaises(TypeError):
                    plan_data_mix({"a": bad}, 10)

    # weights が dict でない場合に TypeError になることを確認する
    def test_weights_not_dict_raises(self):
        with self.assertRaises(TypeError):
            plan_data_mix([("a", 1)], 10)

    # total が負なら ValueError、型違い（bool・float・文字列）なら TypeError になることを確認する
    def test_invalid_total(self):
        with self.assertRaises(ValueError):
            plan_data_mix({"a": 1}, -1)
        for bad in (True, False, 1.0, "10", None):
            with self.subTest(total=bad):
                with self.assertRaises(TypeError):
                    plan_data_mix({"a": 1}, bad)


if __name__ == "__main__":
    unittest.main()
