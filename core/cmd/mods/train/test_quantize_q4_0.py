#!/usr/bin/env python3
# Q4_0 の量子化（U462）の試験。GGUF への組み込みは trainer.py 側の作業で、ここは形式そのものを確かめる。
# {"責務":{"QuantizeQ4Test":"型番号・ブロックの大きさ・nibble の並び・往復の誤差・大きさの減り・拒否を確かめる"},
#  "処理":["ブロックの長さと並びを見る","量子化→復元の誤差が scale 以内か見る","f32・Q8_0 より小さいか見る"],
#  "引数":[],"戻り値":[],"副作用":"なし"}
import sys
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quantize  # noqa: E402


class QuantizeQ4Test(unittest.TestCase):
    def test_constants_match_ggml(self):
        # {"責務":{"test_constants_match_ggml":"型番号 2・ブロック 32 要素・18 バイト"}}
        self.assertEqual((quantize.Q4_0_TYPE_ID, quantize.Q4_0_BLOCK, quantize.Q4_0_BYTES), (2, 32, 18))

    def test_length_and_layout(self):
        # {"責務":{"test_length_and_layout":"長さがブロック数×18 で、nibble の前半・後半の並びが ggml と同じ"}}
        t = torch.arange(32, dtype=torch.float32) - 16  # 最大の絶対値は -16 → scale = 2
        raw = quantize.quantize_q4_0(t)
        self.assertEqual(len(raw), 18)
        self.assertEqual(float(np.frombuffer(raw[:2], dtype=np.float16)[0]), 2.0)
        qs = np.frombuffer(raw[2:], dtype=np.uint8)
        self.assertEqual(int(qs[0] & 15), 0)   # 要素 0（-16）→ 0
        self.assertEqual(int(qs[0] >> 4), 8)   # 要素 16（0）→ 8
        self.assertEqual(int(qs[15] >> 4), 15)  # 要素 31（15）→ 15.5 → 15 に収める

    def test_roundtrip_error_within_scale(self):
        # {"責務":{"test_roundtrip_error_within_scale":"復元の誤差が各ブロックの scale 以内（最大要素は -8 に当たり、丸めは半分刻み）"}}
        g = torch.Generator().manual_seed(0)
        t = torch.randn(4, 96, generator=g) * 3
        back = quantize.dequantize_q4_0(quantize.quantize_q4_0(t), t.shape)
        blocks, bb = t.reshape(-1, 32), back.reshape(-1, 32)
        for a, b in zip(blocks, bb):
            scale = float(a[a.abs().argmax()] / -8.0)
            self.assertLessEqual(float((a - b).abs().max()), abs(scale) * 1.01 + 1e-6)

    def test_zero_block_is_exact(self):
        # {"責務":{"test_zero_block_is_exact":"全部 0 のブロックは 0 に戻り、NaN を出さない"}}
        t = torch.zeros(64)
        t[32:] = torch.linspace(-3, 3, 32)
        back = quantize.dequantize_q4_0(quantize.quantize_q4_0(t), t.shape)
        self.assertTrue(torch.equal(back[:32], torch.zeros(32)))
        self.assertTrue(torch.isfinite(back).all())

    def test_size_is_smaller_than_q8_and_f16(self):
        # {"責務":{"test_size_is_smaller_than_q8_and_f16":"1 要素あたり 4.5 ビットで、Q8_0（8.5）・F16（16）より小さい"}}
        t = torch.randn(1024)
        q4 = len(quantize.quantize_q4_0(t))
        self.assertEqual(q4, 1024 // 32 * 18)
        self.assertLess(q4, 1024 // 32 * 34)
        self.assertLess(q4, 1024 * 2)

    def test_rejects_bad_sizes(self):
        # {"責務":{"test_rejects_bad_sizes":"32 の倍数でない要素数・壊れたバイト列は拒否する"}}
        with self.assertRaises(ValueError):
            quantize.quantize_q4_0(torch.zeros(33))
        with self.assertRaises(ValueError):
            quantize.dequantize_q4_0(b"\x00" * 17, (32,))
        with self.assertRaises(ValueError):
            quantize.dequantize_q4_0(b"\x00" * 18, (64,))

    def test_reader_dequantizes_same_values(self):
        # {"責務":{"test_reader_dequantizes_same_values":"gguf パッケージがあれば、その Q4_0 の復元と一致する（無ければ飛ばす）"}}
        try:
            import gguf
        except ImportError:
            self.skipTest("gguf パッケージが無い")
        t = torch.randn(2, 64)
        raw = np.frombuffer(quantize.quantize_q4_0(t), dtype=np.uint8).reshape(2, -1)
        ref = gguf.quants.dequantize(raw, gguf.GGMLQuantizationType.Q4_0)
        mine = quantize.dequantize_q4_0(raw.tobytes(), (2, 64)).numpy()
        self.assertTrue(np.allclose(ref.reshape(2, 64), mine, atol=1e-6))


if __name__ == "__main__":
    unittest.main()
