# tah_kv_quant_sim の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"一様量子化の復元値と誤差、入力の検査を試験する"}}
import unittest

from tah_kv_quant_sim import quantize_dequantize


class QuantizeDequantizeTest(unittest.TestCase):
    # {"責務":{"QuantizeDequantizeTest":"quantize_dequantize の正常・境界・不正の入力を試験する"}}

    # 試験名: 16 bit は丸めず誤差 0 で原値を返す
    def test_sixteen_bits_is_lossless(self):
        values = [0.1, -2.5, 3.14159]
        result = quantize_dequantize(values, 16)
        self.assertEqual(result["restored"], values)
        self.assertEqual(result["max_abs_error"], 0.0)
        self.assertEqual(result["mean_abs_error"], 0.0)

    # 試験名: 4 bit は 2^4 = 16 段階で、誤差は間隔の半分以下
    def test_four_bits_error_within_half_step(self):
        values = [-1.0, -0.33, 0.0, 0.5, 1.0]
        result = quantize_dequantize(values, 4)
        step = 2.0 * 1.0 / 15
        self.assertLessEqual(result["max_abs_error"], step / 2 + 1e-12)
        self.assertEqual(len(result["restored"]), len(values))
        # 端の値（最大絶対値）は段階の端に一致する
        self.assertAlmostEqual(result["restored"][0], -1.0)
        self.assertAlmostEqual(result["restored"][-1], 1.0)

    # 試験名: ビットが多いほど誤差は小さくなる（8 bit の誤差は 4 bit より小さい）
    def test_more_bits_means_smaller_error(self):
        values = [0.01 * i - 0.5 for i in range(101)]
        err4 = quantize_dequantize(values, 4)["max_abs_error"]
        err8 = quantize_dequantize(values, 8)["max_abs_error"]
        self.assertLess(err8, err4)

    # 試験名: 全要素が 0 の時は誤差 0 で 0 を返す
    def test_all_zero_values(self):
        result = quantize_dequantize([0, 0.0, 0], 8)
        self.assertEqual(result["restored"], [0.0, 0.0, 0.0])
        self.assertEqual(result["max_abs_error"], 0.0)

    # 試験名: 1 件だけの列でも動く（境界）
    def test_single_value(self):
        result = quantize_dequantize([2.0], 4)
        self.assertAlmostEqual(result["restored"][0], 2.0)
        self.assertEqual(result["mean_abs_error"], 0.0)

    # 試験名: 空の列は ValueError
    def test_empty_values_rejected(self):
        with self.assertRaises(ValueError):
            quantize_dequantize([], 8)

    # 試験名: 対応しないビット数は ValueError、整数でない時は TypeError
    def test_bad_bits_rejected(self):
        with self.assertRaises(ValueError):
            quantize_dequantize([1.0], 6)
        with self.assertRaises(TypeError):
            quantize_dequantize([1.0], "8")
        with self.assertRaises(TypeError):
            quantize_dequantize([1.0], True)

    # 試験名: 数値でない要素・NaN・列でない入力を拒否する
    def test_bad_values_rejected(self):
        with self.assertRaises(TypeError):
            quantize_dequantize([1.0, "x"], 8)
        with self.assertRaises(ValueError):
            quantize_dequantize([1.0, float("nan")], 8)
        with self.assertRaises(TypeError):
            quantize_dequantize(1.0, 8)


if __name__ == "__main__":
    unittest.main()
