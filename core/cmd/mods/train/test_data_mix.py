"""data_mix.allocate の試験。"""

import unittest

from data_mix import allocate


class AllocateTest(unittest.TestCase):
    # 合計が total に一致することを確認する
    def test_sum_equals_total(self):
        for total in (1, 7, 100, 999, 12345):
            for weights in (
                {"a": 1, "b": 1, "c": 1},
                {"a": 0.3, "b": 0.3, "c": 0.4},
                {"x": 5, "y": 2.5, "z": 0.1, "w": 17},
            ):
                counts = allocate(total, weights)
                self.assertEqual(sum(counts.values()), total)
                self.assertEqual(list(counts), list(weights))
                for value in counts.values():
                    self.assertIsInstance(value, int)
                    self.assertGreaterEqual(value, 0)

    # 比率が重みに近いことを確認する（各件数は理想値の床か天井になる）
    def test_ratio_close_to_weights(self):
        weights = {"a": 0.5, "b": 0.3, "c": 0.2}
        total = 1000
        counts = allocate(total, weights)
        self.assertEqual(counts, {"a": 500, "b": 300, "c": 200})

        weights = {"a": 1, "b": 2, "c": 4}
        total = 100
        counts = allocate(total, weights)
        self.assertEqual(sum(counts.values()), total)
        for name, weight in weights.items():
            ideal = total * weight / 7
            self.assertLess(abs(counts[name] - ideal), 1.0)

    # 端数の配り方が最大剰余法どおりであることを確認する
    def test_largest_remainder(self):
        # 理想値 3.33, 3.33, 3.33 → 床 3,3,3 の残り1件は挿入順で先頭に配られる
        counts = allocate(10, {"a": 1, "b": 1, "c": 1})
        self.assertEqual(counts, {"a": 4, "b": 3, "c": 3})

        # 理想値 0.5, 9.5 → 残り1件は小数部が大きい方（同点なら挿入順）
        counts = allocate(10, {"a": 1, "b": 19})
        self.assertEqual(counts, {"a": 1, "b": 9})

    # 1種類だけなら全件がその種類に入ることを確認する
    def test_single_kind(self):
        self.assertEqual(allocate(5, {"only": 0.001}), {"only": 5})

    # 不正な total は ValueError になることを確認する
    def test_invalid_total(self):
        for total in (0, -1):
            with self.assertRaises(ValueError):
                allocate(total, {"a": 1})
        with self.assertRaises(ValueError):
            allocate(1.5, {"a": 1})

    # 空の weights は ValueError になることを確認する
    def test_empty_weights(self):
        with self.assertRaises(ValueError):
            allocate(10, {})

    # 負の重みは ValueError になることを確認する
    def test_negative_weight(self):
        with self.assertRaises(ValueError):
            allocate(10, {"a": 1, "b": -2})

    # 0 の重みと非有限の重みは ValueError になることを確認する
    def test_zero_and_nonfinite_weight(self):
        with self.assertRaises(ValueError):
            allocate(10, {"a": 0, "b": 1})
        with self.assertRaises(ValueError):
            allocate(10, {"a": float("inf"), "b": 1})
        with self.assertRaises(ValueError):
            allocate(10, {"a": float("nan"), "b": 1})


if __name__ == "__main__":
    unittest.main()
