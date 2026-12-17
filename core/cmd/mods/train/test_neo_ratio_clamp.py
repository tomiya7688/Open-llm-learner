# neo_ratio_clamp の試験。範囲内・端・範囲外の丸め、NaN・型違い（bool を含む）を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import math
import unittest

from neo_ratio_clamp import neo_ratio_clamp


# {"責務":{"NeoRatioClampTest":"割合の 0.0 から 1.0 への丸め、NaN と型の拒否を確かめる"},
#  "処理":["範囲内の値がそのまま返ることを確かめる","範囲外の値が端に丸められることを確かめる","NaN が ValueError になることを確かめる","bool・str が TypeError になることを確かめる"]}
class NeoRatioClampTest(unittest.TestCase):
    # 正常: 0.0 はそのまま 0.0
    def test_zero_stays_zero(self):
        self.assertEqual(neo_ratio_clamp(0.0), 0.0)

    # 正常: 1.0 はそのまま 1.0
    def test_one_stays_one(self):
        self.assertEqual(neo_ratio_clamp(1.0), 1.0)

    # 正常: 中間の 0.25 はそのまま
    def test_middle_value_unchanged(self):
        self.assertEqual(neo_ratio_clamp(0.25), 0.25)

    # 正常: 0.5 はそのまま
    def test_half_unchanged(self):
        self.assertEqual(neo_ratio_clamp(0.5), 0.5)

    # 正常: 戻り値は float 型（int の 1 を渡しても float）
    def test_int_one_returns_float(self):
        self.assertIsInstance(neo_ratio_clamp(1), float)

    # 正常: 負の値は 0.0 に丸める
    def test_negative_clamped_to_zero(self):
        self.assertEqual(neo_ratio_clamp(-0.3), 0.0)

    # 正常: 1.0 を超える値は 1.0 に丸める
    def test_above_one_clamped_to_one(self):
        self.assertEqual(neo_ratio_clamp(1.7), 1.0)

    # 正常: 1.0 に近い 0.999 はそのまま
    def test_near_one_unchanged(self):
        self.assertEqual(neo_ratio_clamp(0.999), 0.999)

    # 異常: 無限大は範囲外として端に丸める
    def test_infinity_clamped(self):
        self.assertEqual(neo_ratio_clamp(math.inf), 1.0)
        self.assertEqual(neo_ratio_clamp(-math.inf), 0.0)

    # 異常: NaN は ValueError
    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_ratio_clamp(float("nan"))

    # 異常: 0.0 のすぐ下の負は 0.0 に丸める
    def test_tiny_negative_clamped(self):
        self.assertEqual(neo_ratio_clamp(-1e-12), 0.0)

    # 異常: 1.0 のすぐ上は 1.0 に丸める
    def test_tiny_above_one_clamped(self):
        self.assertEqual(neo_ratio_clamp(1.0 + 1e-12), 1.0)

    # 拒否: bool の True は TypeError（1.0 として通さない）
    def test_bool_true_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ratio_clamp(True)

    # 拒否: bool の False は TypeError
    def test_bool_false_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ratio_clamp(False)

    # 拒否: str は TypeError
    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ratio_clamp("0.5")

    # 拒否: None は TypeError
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ratio_clamp(None)


if __name__ == "__main__":
    unittest.main()
