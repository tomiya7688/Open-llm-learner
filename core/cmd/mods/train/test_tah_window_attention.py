# tah_window_attention（窓付き注意）の試験。標準ライブラリの unittest と torch だけを使い、CPU で動かす。
# 判断: 試験の入力は batch=2、length=16、dim=12、heads=2、head_dim=4 の小さい系列にする
# 判断: 窓の外の検査は window=3 で行い、位置 7 以降の出力は位置 0〜4 の入力に依らないことを確かめる
# {"責務":{"module":"窓付き注意の一致・窓の外の無視・引数の検査を試験する"}}
import unittest

import torch

from tah_global_attention import TahGlobalAttention
from tah_window_attention import TahWindowAttention


class TahWindowAttentionTest(unittest.TestCase):
    # {"責務":{"TahWindowAttentionTest":"TahWindowAttention の窓の働きと引数の検査を試験する"}}

    # 試験前の準備: 乱数の種を固定し、入力を作る
    def setUp(self):
        torch.manual_seed(0)
        self.x = torch.randn(2, 16, 12)

    # 試験名: window が系列の長さ以上のとき、通常の因果注意（上三角マスク）と同じ出力になる
    def test_large_window_matches_causal_attention(self):
        window_layer = TahWindowAttention(dim=12, heads=2, head_dim=4, window=16)
        causal_layer = TahGlobalAttention(dim=12, heads=2, head_dim=4)
        # 同じ重みで比べる
        causal_layer.load_state_dict(window_layer.state_dict())
        with torch.no_grad():
            out_window = window_layer(self.x)
            out_causal = causal_layer(self.x)
        self.assertTrue(torch.allclose(out_window, out_causal, atol=1e-6))

    # 試験名: 窓の外の入力を変えても、窓の中の出力は変わらない
    def test_outside_window_is_ignored(self):
        layer = TahWindowAttention(dim=12, heads=2, head_dim=4, window=3)
        with torch.no_grad():
            base = layer(self.x)
            changed = self.x.clone()
            # 位置 0〜4 を変える。位置 7 以降の窓（5 から始まる以上）には入らない
            changed[:, :5] = torch.randn(2, 5, 12)
            out = layer(changed)
        self.assertTrue(torch.allclose(base[:, 7:], out[:, 7:], atol=1e-6))
        # 窓の中の位置（位置 5 と 6 の出力は変わる）も確かめる
        self.assertFalse(torch.allclose(base[:, 5:7], out[:, 5:7], atol=1e-6))

    # 試験名: window が 0 や負の数、小数、bool のときは ValueError になる
    def test_invalid_window_raises_value_error(self):
        for bad in (0, -1, 2.5, True):
            with self.subTest(window=bad):
                with self.assertRaises(ValueError):
                    TahWindowAttention(dim=12, heads=2, head_dim=4, window=bad)


if __name__ == "__main__":
    unittest.main()
