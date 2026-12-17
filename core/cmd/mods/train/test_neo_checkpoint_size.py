# neo_checkpoint_size の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"チェックポイントの大きさの見積もり、既定値、不正な入力の拒否を試験する"}}
import unittest

from neo_checkpoint_size import estimate_checkpoint_bytes


class EstimateCheckpointBytesTest(unittest.TestCase):
    # {"責務":{"EstimateCheckpointBytesTest":"estimate_checkpoint_bytes の計算結果と、拒否する入力を試験する"}}

    # 試験名: 既定値（重み 2 バイト、倍率 2.0）で、params × 2 × 3 になる
    def test_default_values(self):
        # 1000 × 2 × 3 = 6000
        self.assertEqual(estimate_checkpoint_bytes(1000), 6000)
        self.assertIsInstance(estimate_checkpoint_bytes(1000), int)

    # 試験名: 倍率が 0 なら、重みだけの大きさになる
    def test_zero_factor_counts_weights_only(self):
        self.assertEqual(estimate_checkpoint_bytes(1000, 4, 0), 4000)
        self.assertEqual(estimate_checkpoint_bytes(1000, 4, 0.0), 4000)

    # 試験名: 小数になる時は切り捨てる
    def test_fraction_is_truncated(self):
        # 3 × 1 × 1.5 = 4.5 → 4
        self.assertEqual(estimate_checkpoint_bytes(3, 1, 0.5), 4)

    # 試験名: パラメーター数が 0 なら、0 を返す
    def test_zero_params(self):
        self.assertEqual(estimate_checkpoint_bytes(0), 0)

    # 試験名: 不正な値（負のパラメーター、重みが 0、負の倍率、NaN、無限大）は ValueError になる
    def test_invalid_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            estimate_checkpoint_bytes(-1)
        with self.assertRaises(ValueError):
            estimate_checkpoint_bytes(10, 0)
        with self.assertRaises(ValueError):
            estimate_checkpoint_bytes(10, 2, -0.1)
        with self.assertRaises(ValueError):
            estimate_checkpoint_bytes(10, 2, float("nan"))
        with self.assertRaises(ValueError):
            estimate_checkpoint_bytes(10, 2, float("inf"))

    # 試験名: 型が違う入力（小数のパラメーター、文字列の倍率、bool）は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            estimate_checkpoint_bytes(1.5)
        with self.assertRaises(TypeError):
            estimate_checkpoint_bytes(10, True)
        with self.assertRaises(TypeError):
            estimate_checkpoint_bytes(10, 2, "2")
        with self.assertRaises(TypeError):
            estimate_checkpoint_bytes(10, 2, True)


if __name__ == "__main__":
    unittest.main()
