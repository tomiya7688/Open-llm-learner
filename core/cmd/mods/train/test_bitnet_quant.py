"""bitnet_quant.quantize_ternary の単体試験。"""

import math
import unittest

from bitnet_quant import quantize_ternary


class QuantizeTernaryTest(unittest.TestCase):
    # 正常系: 平均絶対値で割って -1・0・1 に丸められることを確認する
    def test_normal_values_and_scale(self):
        # 平均絶対値 = (0.1 + 2.0 + 0.9 + 1.0) / 4 = 1.0 とする
        result = quantize_ternary([0.1, -2.0, 0.9, 1.0])
        self.assertEqual(result["values"], [0, -1, 1, 1])
        self.assertAlmostEqual(result["scale"], 1.0)
        self.assertIsInstance(result["scale"], float)
        for v in result["values"]:
            self.assertIsInstance(v, int)

    # 空の入力は ValueError になることを確認する
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            quantize_ternary([])

    # NaN・無限大・非数値が含まれると ValueError になることを確認する
    def test_non_finite_or_non_numeric_raises(self):
        for bad in (math.nan, math.inf, -math.inf, "1.0", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    quantize_ternary([1.0, bad])

    # 全部 0 の場合は scale が 1.0 となり、値も全部 0 になることを確認する
    def test_all_zero(self):
        result = quantize_ternary([0.0, 0, 0.0])
        self.assertEqual(result["values"], [0, 0, 0])
        self.assertEqual(result["scale"], 1.0)

    # 符号が保たれ、正の値は正、負の値は負になることを確認する
    def test_sign_is_preserved(self):
        weights = [3.0, -3.0, 0.0, 2.0, -2.0]
        result = quantize_ternary(weights)
        self.assertEqual(result["values"], [1, -1, 0, 1, -1])
        for w, v in zip(weights, result["values"]):
            if w > 0:
                self.assertEqual(v, 1)
            elif w < 0:
                self.assertEqual(v, -1)

    # 絶対値が大きい要素も -1・1 に丸め込まれ、範囲外にならないことを確認する
    def test_clipping_to_ternary_range(self):
        result = quantize_ternary([100.0, -100.0, 0.001])
        self.assertTrue(all(v in (-1, 0, 1) for v in result["values"]))
        self.assertEqual(result["values"][0], 1)
        self.assertEqual(result["values"][1], -1)


if __name__ == "__main__":
    unittest.main()
