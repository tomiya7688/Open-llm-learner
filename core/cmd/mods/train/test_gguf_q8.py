#!/usr/bin/env python3
# GGUF の重みを Q8_0 で書き出す処理の試験。
# {"責務":{"GgufQ8Test":"Q8_0 の型番号・バイト長・読み戻しの誤差・32 の倍数でない時の拒否・読み取り器での読み込みを確かめる"},
#  "処理":["書いた GGUF を読み戻し、型番号とブロックを調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
from test_gguf_f16 import first_tensor_info  # noqa: E402


# {"責務":{"decode_blocks":"Q8_0 のバイト列を f32 の配列に戻す"},
#  "引数":{"raw":"ブロックの並び"},"戻り値":{"values":"(scale の配列, 復元した値の配列)"}}
def decode_blocks(raw):
    n = len(raw) // 34
    scales, vals = [], []
    for i in range(n):
        blk = raw[34 * i:34 * i + 34]
        (sc,) = np.frombuffer(blk[:2], dtype=np.float16)
        q = np.frombuffer(blk[2:], dtype=np.int8).astype(np.float32)
        scales.append(float(sc))
        vals.append(q * float(sc))
    return np.array(scales), np.concatenate(vals)


class GgufQ8Test(unittest.TestCase):
    def _state(self):
        g = torch.Generator().manual_seed(0)
        return {"w": torch.randn(3, 64, generator=g) * 2}

    def _write(self, state):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            size = trainer.write_gguf(str(path), state, {"general.architecture": "x"}, dtype="q8_0")
            data = path.read_bytes()
        self.assertEqual(size, len(data))
        return data

    def test_type_id_and_length(self):
        state = self._state()
        data = self._write(state)
        ttype, _, dims = first_tensor_info(data)
        self.assertEqual(ttype, 8)
        self.assertEqual(dims, (64, 3))
        blocks = 3 * 64 // 32
        self.assertEqual(len(trainer.quantize_q8_0(state["w"])), blocks * 34)
        self.assertEqual(len(data[-blocks * 34:]), blocks * 34)

    def test_roundtrip_error_within_half_scale(self):
        state = self._state()
        raw = self._write(state)[-(3 * 64 // 32) * 34:]
        scales, back = decode_blocks(raw)
        orig = state["w"].numpy().reshape(-1)
        for i, sc in enumerate(scales):
            err = np.abs(orig[32 * i:32 * i + 32] - back[32 * i:32 * i + 32]).max()
            self.assertLessEqual(err, sc / 2 * 1.001 + 1e-7)

    def test_zero_block_and_clamp(self):
        t = torch.zeros(64)
        t[32:] = torch.linspace(-3, 3, 32)
        raw = trainer.quantize_q8_0(t)
        self.assertEqual(raw[:34], b"\x00" * 34)
        q = np.frombuffer(raw[36:68], dtype=np.int8)
        self.assertEqual(int(q.min()), -127)
        self.assertEqual(int(q.max()), 127)
        self.assertLessEqual(int(np.abs(q).max()), 127)

    def test_non_multiple_of_32_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "x.gguf"
            # 2 次元以上は量子化の対象なので、要素数 33（32 の倍数でない）は拒否される
            with self.assertRaises(trainer.InputError):
                trainer.write_gguf(str(out), {"w": torch.zeros(3, 11)}, {}, dtype="q8_0")
            self.assertFalse(out.exists())

    def test_one_dim_not_quantized_so_not_rejected(self):
        # 設計（U622）: 1 次元（正規化の重み）は量子化せず F32 で書くため、32 の倍数でなくても書ける
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "x.gguf"
            trainer.write_gguf(str(out), {"w": torch.zeros(33)}, {}, dtype="q8_0")
            self.assertTrue(out.exists())

    def test_reader_reads_q8_0(self):
        try:
            import gguf
        except ImportError:
            self.skipTest("gguf パッケージが無い")
        state = self._state()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            trainer.write_gguf(str(path), state, {"general.architecture": "x"}, dtype="q8_0")
            t = gguf.GGUFReader(str(path)).tensors[0]
            self.assertEqual(int(t.tensor_type), 8)
            deq = gguf.quants.dequantize(t.data, gguf.GGMLQuantizationType.Q8_0).reshape(3, 64)
            self.assertLess(float(np.abs(deq - state["w"].numpy()).max()), 0.05)


if __name__ == "__main__":
    unittest.main()
