# tah_delta_layer（記憶層）の試験。標準ライブラリの unittest と torch だけを使い、CPU で動かす。
# 判断: 試験の入力は batch=2、length=16、dim=12、heads=2、head_dim=4 の小さい系列にする
# {"責務":{"module":"記憶層の形・因果性・決定性・引数の検査を試験する"}}
import unittest

import torch

from tah_delta_layer import TahDeltaLayer


class TahDeltaLayerTest(unittest.TestCase):
    # {"責務":{"TahDeltaLayerTest":"TahDeltaLayer の形・因果性・決定性を試験する"}}

    # 試験前の準備: 乱数の種を固定し、小さい層と入力を作る
    def setUp(self):
        torch.manual_seed(0)
        self.layer = TahDeltaLayer(dim=12, heads=2, head_dim=4)
        self.x = torch.randn(2, 16, 12)

    # 試験名: 出力は入力と同じ (batch, length, dim) の形になる
    def test_output_shape_matches_input(self):
        out = self.layer(self.x)
        self.assertEqual(tuple(out.shape), (2, 16, 12))

    # 試験名: 位置 t より後の入力を変えても、位置 t までの出力は変わらない（因果性）
    def test_output_is_causal(self):
        with torch.no_grad():
            base = self.layer(self.x)
            changed = self.x.clone()
            changed[:, 8:] = torch.randn(2, 8, 12)
            out = self.layer(changed)
        self.assertTrue(torch.allclose(base[:, :8], out[:, :8], atol=1e-6))
        # 変えた位置の出力は変わる（試験が空振りしていないことの確認）
        self.assertFalse(torch.allclose(base[:, 8:], out[:, 8:], atol=1e-6))

    # 試験名: 同じ入力と同じ重みなら、何度呼んでも同じ出力になる（決定性）
    def test_same_input_gives_same_output(self):
        with torch.no_grad():
            first = self.layer(self.x)
            second = self.layer(self.x)
        self.assertTrue(torch.equal(first, second))

    # 試験名: 次元の数が合わない入力は ValueError になる
    def test_wrong_dim_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.layer(torch.randn(2, 16, 5))


if __name__ == "__main__":
    unittest.main()
