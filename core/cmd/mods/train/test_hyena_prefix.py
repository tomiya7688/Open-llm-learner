#!/usr/bin/env python3
# Hyena の prefix 不変の試験。同じ先頭を持つ長い系列と短い系列で、フィルタと出力の先頭が一致することを確かめる。
# {"責務":{"HyenaPrefixTest":"位置が系列長に依らないこと、フィルタの先頭が長さに依らないこと、モデルの出力の先頭が一致することを確かめる"},
#  "処理":["同じ先頭を持つ 2 つの系列をモデルに通し、短い方の出力と長い方の先頭を比べる","フィルタを長さ違いで作り、先頭の値を比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"書かない"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hyena_arch  # noqa: E402


class HyenaPrefixTest(unittest.TestCase):
    def test_filter_prefix_independent_of_length(self):
        # {"責務":{"test_filter_prefix_independent_of_length":"長さ 12 と 40 のフィルタの先頭 12 個が一致する"}}
        torch.manual_seed(0)
        f = hyena_arch.HyenaFilter(16).eval()
        with torch.no_grad():
            short = f(12, torch.device("cpu"))
            long = f(40, torch.device("cpu"))
        self.assertTrue(torch.allclose(short, long[:12], atol=1e-6))

    def test_model_output_prefix_invariant(self):
        # {"責務":{"test_model_output_prefix_invariant":"同じ先頭を持つ長い系列の出力の先頭が、短い系列の出力と一致する"}}
        torch.manual_seed(0)
        m = hyena_arch.HyenaLM(16, 2, 256).eval()
        prefix = torch.randint(0, 256, (1, 12))
        tail = torch.randint(0, 256, (1, 28))
        short = prefix
        long = torch.cat([prefix, tail], dim=1)
        with torch.no_grad():
            out_short = m(short)
            out_long = m(long)
        self.assertTrue(torch.allclose(out_short, out_long[:, :12], atol=1e-5))


if __name__ == "__main__":
    unittest.main()
