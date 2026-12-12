#!/usr/bin/env python3
# Q4_0 のブロックのバイト配置が ggml（llama.cpp）の block_q4_0 と同じことを固定する試験（U620）。
# {"責務":{"Q40LlamaLayoutTest":"既知の 32 要素の入力に対する 18 バイトのブロックを、ggml の規則（d = 符号つき最大 / -8・f16 の scale・下位に前半・上位に後半・オフセット 8）の手計算と照らす"},
#  "処理":["0..31 の入力のブロックのバイトを固定値と比べる","全部 0 のブロックは scale 0・全ニブル 8 になるか見る","復元が (q-8)*d になるか見る","gguf の参照の復元（あれば）と一致するか見る"],
#  "引数":[],"戻り値":[]}
import struct
import sys
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quantize  # noqa: E402

try:
    from gguf import GGMLQuantizationType, quants  # noqa: E402
except ImportError:  # 参照の読み取り器が無い環境では、参照との照合だけ飛ばす
    quants = None


class Q40LlamaLayoutTest(unittest.TestCase):
    # {"責務":{"test_known_vector_bytes":"x = 0..31 のブロックのバイト列を固定値と照らす"},
    #  "補足":["符号つき最大は 31 なので d = 31/-8 を f16 に丸めた値","q = min(15, int(x/d + 8.5))。要素 j と j+16 が 1 バイトの下位・上位"]}
    def test_known_vector_bytes(self):
        x = torch.arange(32, dtype=torch.float32)
        raw = quantize.quantize_q4_0(x, "x")
        self.assertEqual(len(raw), 18)
        d = np.float16(31.0 / -8.0)
        self.assertEqual(raw[:2], struct.pack("<e", float(d)))  # scale は先頭 2 バイトの f16（リトルエンディアン）
        d32 = float(d)
        qs = [min(15, int(v / d32 + 8.5)) for v in range(32)]
        expect = bytes(qs[j] | (qs[j + 16] << 4) for j in range(16))
        self.assertEqual(raw[2:], expect)
        # 先頭のバイトを直接固定する（要素 0 と 16: x/d = 0 と -4.13 → q = 8 と 4）
        self.assertEqual(raw[2], 8 | (4 << 4))

    # {"責務":{"test_zero_block":"全部 0 のブロックは scale が -0.0 で全ニブルが 8（復元すると 0）"}}
    def test_zero_block(self):
        raw = quantize.quantize_q4_0(torch.zeros(32), "z")
        # scale は 0 / -8 = -0.0（f16 で 0x8000）。ggml の d = max * (1/-8) も -0.0 になる
        self.assertEqual(raw, b"\x00\x80" + bytes([0x88] * 16))

    # {"責務":{"test_dequant_formula":"手で作ったブロックが (q-8)*d に戻る（下位が前半・上位が後半）"}}
    def test_dequant_formula(self):
        raw = struct.pack("<e", 0.5) + bytes([0x0F, 0xF0] + [0x88] * 14)
        out = quantize.dequantize_q4_0(raw, (32,)).numpy()
        self.assertEqual(out[0], (15 - 8) * 0.5)  # 0 番目はバイト 0 の下位
        self.assertEqual(out[16], (0 - 8) * 0.5)  # 16 番目はバイト 0 の上位
        self.assertEqual(out[1], (0 - 8) * 0.5)
        self.assertEqual(out[17], (15 - 8) * 0.5)

    # {"責務":{"test_matches_gguf_reference":"gguf の参照の復元が、この MOD の復元と一致する（参照が無い環境では飛ばす）"}}
    @unittest.skipIf(quants is None, "gguf が無い")
    def test_matches_gguf_reference(self):
        torch.manual_seed(0)
        x = torch.randn(8, 64)
        raw = quantize.quantize_q4_0(x, "x")
        ref = quants.dequantize(np.frombuffer(raw, dtype=np.uint8).reshape(8, -1), GGMLQuantizationType.Q4_0)
        mine = quantize.dequantize_q4_0(raw, (8, 64)).numpy()
        self.assertEqual(float(np.abs(ref - mine).max()), 0.0)


if __name__ == "__main__":
    unittest.main()
