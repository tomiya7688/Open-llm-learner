import unittest

from neo_cost_estimate_text import neo_cost_estimate_text


class NeoCostEstimateTextTest(unittest.TestCase):
    # 正常系: 単価の掛け算と小数 1 桁の表示を確認する

    def test_multiplies_kwh_by_unit_price(self):
        self.assertEqual(neo_cost_estimate_text(2.0, 1.0), "約 31.0 円")
        self.assertEqual(neo_cost_estimate_text(1.0, 0.1), "約 3.1 円")

    def test_zero_cost(self):
        self.assertEqual(neo_cost_estimate_text(0.0, 0.0), "約 0.0 円")

    def test_rounds_to_one_decimal(self):
        # 0.496 は小数 1 桁で 0.5 に切り上げる
        self.assertEqual(neo_cost_estimate_text(1.0, 0.016), "約 0.5 円")
        # 0.3999 は 0.4 になる
        self.assertEqual(neo_cost_estimate_text(1.0, 0.0129), "約 0.4 円")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_cost_estimate_text(-1.0, 1.0)
        with self.assertRaises(ValueError):
            neo_cost_estimate_text(1.0, -0.1)
        with self.assertRaises(ValueError):
            neo_cost_estimate_text(1.0, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_cost_estimate_text(True, 1.0)
        with self.assertRaises(TypeError):
            neo_cost_estimate_text(1.0, "1.0")
