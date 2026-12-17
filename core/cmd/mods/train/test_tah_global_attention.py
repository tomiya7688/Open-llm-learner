# tah_global_attention（全体注意）の試験。標準ライブラリの unittest と torch だけを使い、CPU で動かす。
# 判断: 試験の入力は batch=2、length=16、dim=12、heads=2、head_dim=4 の小さい系列にする
# {"責務":{"module":"全体注意の形・因果性・窓付き注意との一致を試験する"}}
import unittest

import torch

from tah_global_attention import TahGlobalAttention
from tah_window_attention import TahWindowAttention


class TahGlobalAttentionTest(unittest.TestCase):
    # {"責務":{"TahGlobalAttentionTest":"TahGlobalAttention の形・因果性・窓付き注意との一致を試験する"}}

    # 試験前の準備: 乱数の種を固定し、層と入力を作る
    def setUp(self):
        torch.manual_seed(0)
        self.layer = TahGlobalAttention(dim=12, heads=2, head_dim=4)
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
            changed[:, 10:] = torch.randn(2, 6, 12)
            out = self.layer(changed)
        self.assertTrue(torch.allclose(base[:, :10], out[:, :10], atol=1e-6))
        self.assertFalse(torch.allclose(base[:, 10:], out[:, 10:], atol=1e-6))

    # 試験名: window を系列の長さ以上にした窓付き注意と、同じ重みで同じ出力になる
    def test_matches_window_attention_with_full_window(self):
        window_layer = TahWindowAttention(dim=12, heads=2, head_dim=4, window=16)
        window_layer.load_state_dict(self.layer.state_dict())
        with torch.no_grad():
            out_global = self.layer(self.x)
            out_window = window_layer(self.x)
        self.assertTrue(torch.allclose(out_global, out_window, atol=1e-6))


if __name__ == "__main__":
    unittest.main()
