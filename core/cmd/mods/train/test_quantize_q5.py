#!/usr/bin/env python3
# q5_0・q4_1・q5_1 の量子化・逆量子化の試験（U563）。
# {"責務":{"QuantizeQ5Test":"三つの型の往復誤差・ブロックの境界・大きさ・拒否・対応表を確かめる"},"処理":["乱数の重みを量子化して戻し、誤差が scale 以内か見る","要素数が 32 の倍数でない・空・非有限・不正なバイト列を拒否するか見る"],"引数":[],"戻り値":[]}
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quantize  # noqa: E402
import trainer  # noqa: E402

# 型名 → (量子化, 逆量子化, 1 ブロックのバイト数, 1 ステップの幅を scale の何倍で許すか)
CASES = {
    "q5_0": (quantize.quantize_q5_0, quantize.dequantize_q5_0, 22),
    "q4_1": (quantize.quantize_q4_1, quantize.dequantize_q4_1, 20),
    "q5_1": (quantize.quantize_q5_1, quantize.dequantize_q5_1, 24),
}


class QuantizeQ5Test(unittest.TestCase):
    def test_roundtrip_within_scale(self):
        # {"責務":{"test_roundtrip_within_scale":"往復の誤差が各ブロックの scale 以内（m の f16 丸めの余地を足す）で、大きさが仕様通り"}}
        g = torch.Generator().manual_seed(3)
        w = torch.randn(6, 64, generator=g)
        for kind, (q, dq, size) in CASES.items():
            raw = q(w)
            self.assertEqual(len(raw), 6 * 64 // 32 * size, kind)
            back = dq(raw, tuple(w.shape))
            arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, size)
            scale = np.abs(arr[:, :2].copy().view(np.float16).astype(np.float32)).reshape(6, 2, 1)
            err = (back - w).abs().numpy().reshape(6, 2, 32)
            self.assertTrue((err <= scale + 2e-3).all(), (kind, float(err.max())))

    def test_more_bits_more_accurate(self):
        # {"責務":{"test_more_bits_more_accurate":"5 ビットは 4 ビットより誤差が小さい"}}
        w = torch.randn(8, 64, generator=torch.Generator().manual_seed(4))
        e = {k: float((dq(q(w), tuple(w.shape)) - w).abs().mean()) for k, (q, dq, _) in CASES.items()}
        e["q4_0"] = float((quantize.dequantize_q4_0(quantize.quantize_q4_0(w), tuple(w.shape)) - w).abs().mean())
        self.assertLess(e["q5_0"], e["q4_0"])
        self.assertLess(e["q5_1"], e["q4_1"])

    def test_block_boundary(self):
        # {"責務":{"test_block_boundary":"ちょうど 1 ブロック・2 ブロックの境界で、後ろのブロックが前に漏れない"}}
        for kind, (q, dq, size) in CASES.items():
            one = torch.linspace(-1, 1, 32)
            self.assertEqual(len(q(one)), size)
            two = torch.cat([one, one * 100])
            back = dq(q(two), (64,))
            self.assertLess(float((back[:32] - one).abs().max()), 0.1, kind)
            self.assertLess(float((back[32:] - one * 100).abs().max()), 10, kind)

    def test_constant_and_zero_blocks(self):
        # {"責務":{"test_constant_and_zero_blocks":"全 0・定数のブロックで 0 割りにならず、ほぼ元に戻る"}}
        for kind, (q, dq, _) in CASES.items():
            for v in (0.0, 0.5):
                back = dq(q(torch.full((32,), v)), (32,))
                self.assertTrue(torch.isfinite(back).all(), kind)
                self.assertLess(float((back - v).abs().max()), 0.05, kind)

    def test_known_layout_q5_0(self):
        # {"責務":{"test_known_layout_q5_0":"Q5_0 の上位ビットが qh の j 番目に入る（最大要素は q=0 で上位ビット 0、0 は q=16 で 1、0.5 は q=24 で 1）"}}
        x = torch.zeros(32)
        x[0] = -1.0  # 絶対値最大 → scale = 1/16、q[0] = 0
        x[17] = 0.5
        raw = quantize.quantize_q5_0(x)
        qh = int.from_bytes(raw[2:6], "little")
        self.assertFalse(qh & (1 << 0))
        self.assertTrue(qh & (1 << 17))
        self.assertTrue(qh & (1 << 5))
        self.assertEqual(raw[6] & 15, 0)  # 要素 0 の下位 4 ビット
        self.assertEqual(raw[6 + 1] >> 4, 8)  # 要素 17 は後半の 1 番目（バイト 1 の上位）で q=24 の下位 4 ビットは 8
        back = quantize.dequantize_q5_0(raw, (32,))
        self.assertAlmostEqual(float(back[0]), -1.0, places=3)
        self.assertAlmostEqual(float(back[17]), 0.5, places=3)

    def test_reject_bad_inputs(self):
        # {"責務":{"test_reject_bad_inputs":"端数・空・NaN・無限大・テンソルでない入力・不正なバイト列・形の不一致を拒否する"}}
        for kind, (q, dq, size) in CASES.items():
            for bad in (torch.zeros(31), torch.zeros(33), torch.zeros(0)):
                with self.assertRaises(ValueError, msg=kind):
                    q(bad)
            for v in (float("nan"), float("inf")):
                t = torch.zeros(32)
                t[3] = v
                with self.assertRaises(ValueError, msg=kind):
                    q(t)
            with self.assertRaises(ValueError):
                q([1.0] * 32)
            good = q(torch.randn(32))
            for raw, shape in ((good[:-1], (32,)), (b"", (32,)), ("x", (32,)), (good, (64,)), (good + good, (32,))):
                with self.assertRaises(ValueError, msg=(kind, shape)):
                    dq(raw, shape)

    def test_table_and_unknown_type(self):
        # {"責務":{"test_table_and_unknown_type":"対応表の型番号が ggml と一致し、未対応の型名は表に無い"}}
        self.assertEqual({k: v[0] for k, v in quantize.GGUF_BLOCK_QUANTS.items()}, {"q4_0": 2, "q5_0": 6, "q4_1": 3, "q5_1": 7})
        for name in ("q8_0", "q2_k", "q5", ""):
            self.assertNotIn(name, quantize.GGUF_BLOCK_QUANTS)

    # {"責務":{"test_write_gguf_q5_0_readback":"write_gguf の q5_0 の書き出しを読み戻し、型番号・バイト列・1 次元が F32 のままであることを確かめる（U585）"},"引数":[],"戻り値":[]}
    def test_write_gguf_q5_0_readback(self):
        w = torch.randn(4, 32, generator=torch.Generator().manual_seed(7))
        norm = torch.randn(32, generator=torch.Generator().manual_seed(8))
        with tempfile.TemporaryDirectory() as d:
            path = str(Path(d) / "m.gguf")
            size = trainer.write_gguf(path, {"w": w, "norm": norm}, {}, dtype="q5_0")
            data = Path(path).read_bytes()
            self.assertEqual(len(data), size)
            self.assertEqual(data[:4], b"GGUF")
            n_tensors = struct.unpack_from("<Q", data, 8)[0]
            pos = 24  # マジック 4 + 版 4 + テンソル数 8 + 項目数 8（項目は空）
            infos = {}
            for _ in range(n_tensors):
                ln = struct.unpack_from("<Q", data, pos)[0]
                name = data[pos + 8:pos + 8 + ln].decode()
                pos += 8 + ln
                nd = struct.unpack_from("<I", data, pos)[0]
                pos += 4 + 8 * nd
                ttype, off = struct.unpack_from("<IQ", data, pos)
                pos += 12
                infos[name] = (ttype, off)
            base = pos + (-pos) % 32
            self.assertEqual(infos["w"][0], 6)  # Q5_0
            self.assertEqual(infos["norm"][0], 0)  # 1 次元は F32 のまま
            raw = data[base + infos["w"][1]:base + infos["w"][1] + 4 * 22]
            self.assertEqual(raw, quantize.quantize_q5_0(w))
            back = quantize.dequantize_q5_0(raw, (4, 32))
            self.assertLess(float((back - w).abs().max()), float(w.abs().max()) / 15 + 1e-3)
            nraw = data[base + infos["norm"][1]:base + infos["norm"][1] + 128]
            self.assertTrue(torch.equal(torch.frombuffer(bytearray(nraw), dtype=torch.float32), norm))
            for dt in ("q4_1", "q5_1"):  # 他の二つも書ける
                trainer.write_gguf(str(Path(d) / f"{dt}.gguf"), {"w": w}, {}, dtype=dt)
            with self.assertRaises(trainer.InputError):
                trainer.write_gguf(str(Path(d) / "x.gguf"), {"w": w}, {}, dtype="q6_0")


if __name__ == "__main__":
    unittest.main()
