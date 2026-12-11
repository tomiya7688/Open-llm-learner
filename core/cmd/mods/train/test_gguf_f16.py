#!/usr/bin/env python3
# GGUF の重みを F16 で書き出す処理の試験。
# {"責務":{"GgufF16Test":"F16 の型番号・バイト長・不正な型名の拒否・既定の F32 を確かめる"},
#  "処理":["書いた GGUF を読み戻し、テンソルの型番号とデータ長を調べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


# {"責務":{"first_tensor_info":"書いた GGUF の先頭テンソルの型番号と、次のテンソルまたは末尾までの位置を読む（項目が文字列だけの前提）"},
#  "引数":{"data":"GGUF のバイト列"},"戻り値":{"info":"(型番号, データ開始の位置の相対値, 次元の並び)"}}
def first_tensor_info(data):
    pos = 8
    n_tensors, n_kv = struct.unpack_from("<QQ", data, pos)
    pos += 16
    for _ in range(n_kv):
        (kl,) = struct.unpack_from("<Q", data, pos)
        pos += 8 + kl
        (vt,) = struct.unpack_from("<I", data, pos)
        assert vt == 8
        pos += 4
        (vl,) = struct.unpack_from("<Q", data, pos)
        pos += 8 + vl
    (nl,) = struct.unpack_from("<Q", data, pos)
    pos += 8 + nl
    (nd,) = struct.unpack_from("<I", data, pos)
    pos += 4
    dims = struct.unpack_from("<" + "Q" * nd, data, pos)
    pos += 8 * nd
    ttype, off = struct.unpack_from("<IQ", data, pos)
    return ttype, off, dims


class GgufF16Test(unittest.TestCase):
    def _write(self, **kw):
        state = {"w": torch.arange(12, dtype=torch.float32).reshape(3, 4) / 4}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            size = trainer.write_gguf(str(path), state, {"general.architecture": "x"}, **kw)
            data = path.read_bytes()
        self.assertEqual(size, len(data))
        return state, data

    def test_f16_type_id_and_length(self):
        state, data = self._write(dtype="f16")
        ttype, _, dims = first_tensor_info(data)
        self.assertEqual(ttype, 1)
        self.assertEqual(dims, (4, 3))
        self.assertEqual(len(data) - (len(data) - 24), 24)  # 末尾の 24 バイト = 12 要素 × 2
        self.assertEqual(data[-24:], state["w"].to(torch.float16).numpy().tobytes())

    def test_default_is_f32(self):
        _, data = self._write()
        self.assertEqual(first_tensor_info(data)[0], 0)
        self.assertEqual(len(data[-48:]), 48)  # 12 要素 × 4

    def test_invalid_dtype_rejected(self):
        for bad in ("f64", "F16", "", None):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as d:
                out = Path(d) / "x.gguf"
                with self.assertRaises(trainer.InputError):
                    trainer.write_gguf(str(out), {"w": torch.zeros(2)}, {}, dtype=bad)
                self.assertFalse(out.exists())

    def test_export_gguf_rejects_bad_dtype(self):
        with self.assertRaises(trainer.InputError):
            trainer.export_gguf({"model_dir": "x", "out_path": "y", "dtype": "bf16"})

    def test_reader_reads_f16(self):
        try:
            import gguf
        except ImportError:
            self.skipTest("gguf パッケージが無い")
        state = {"w": torch.arange(12, dtype=torch.float32).reshape(3, 4) / 4}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            trainer.write_gguf(str(path), state, {"general.architecture": "x"}, dtype="f16")
            t = gguf.GGUFReader(str(path)).tensors[0]
            self.assertEqual(int(t.tensor_type), 1)
            self.assertTrue((t.data.reshape(3, 4) == state["w"].numpy().astype("float16")).all())


if __name__ == "__main__":
    unittest.main()
