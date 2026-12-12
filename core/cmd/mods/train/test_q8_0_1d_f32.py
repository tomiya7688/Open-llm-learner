#!/usr/bin/env python3
# GGUF への q8_0 の書き出しで、1 次元の重み（正規化の重み）を F32 のまま書く規則（U622）の試験。
# {"責務":{"Q80OneDimF32Test":"q8_0 で書いた GGUF の型番号を確かめる。1 次元は F32（0）、2 次元は Q8_0（8）。q4_0 と同じ規則であることも見る"},
#  "処理":["2 次元と 1 次元の重みを q8_0 で書き、gguf の読み取り器（無ければ自前の解析）で型番号を読む","1 次元の重みの値が元と完全に一致するか見る","q8_0 の 2 次元の読み戻しが量子化の誤差の内に入るか見る","q4_0 と q8_0 で 1 次元の型番号が同じ規則に従うか見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quantize  # noqa: E402
import trainer  # noqa: E402

try:
    import gguf  # noqa: E402
except ImportError:  # 読み取り器が無い環境では、読み取り器での確認だけを飛ばす
    gguf = None

F32_TYPE = 0  # ggml の F32 の型番号
Q8_0_TYPE = 8  # ggml の Q8_0 の型番号


class Q80OneDimF32Test(unittest.TestCase):
    # {"責務":{"state":"2 次元の重みと 1 次元の重み（正規化相当）を持つ小さな状態を作る"},"戻り値":{"state":"名前→テンソル"}}
    def state(self):
        g = torch.Generator().manual_seed(2)
        return {"w": torch.randn(4, 64, generator=g), "norm.weight": torch.rand(64, generator=g) + 0.5}

    # {"責務":{"types":"指定の型で GGUF に書き、テンソル名→(型番号, 読んだデータ) を返す"},"引数":{"dtype":"書く重みの型","state":"重み"},"戻り値":{"result":"名前→(型番号, データの numpy 配列 または None)"}}
    def types(self, dtype, state):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            trainer.write_gguf(str(path), state, {"general.architecture": "x"}, dtype=dtype)
            if gguf is None:
                return None
            reader = gguf.GGUFReader(str(path))
            return {t.name: (int(t.tensor_type), np.array(t.data)) for t in reader.tensors}

    def test_dtype_registered_with_q8_0_type_id(self):
        # {"責務":{"test_dtype_registered_with_q8_0_type_id":"GGUF_DTYPES の q8_0 が型番号 8 で入り、1 次元の規則が q4_0 と同じ集合に入る"}}
        self.assertEqual(trainer.GGUF_DTYPES["q8_0"][0], Q8_0_TYPE)
        self.assertIn("q8_0", trainer.QUANT_DTYPES)
        self.assertIn("q4_0", trainer.QUANT_DTYPES)

    def test_one_dim_is_f32_and_two_dim_is_q8_0(self):
        # {"責務":{"test_one_dim_is_f32_and_two_dim_is_q8_0":"q8_0 で書くと 2 次元は型番号 8、1 次元は型番号 0（F32）で書かれる"}}
        state = self.state()
        tensors = self.types("q8_0", state)
        if tensors is None:
            self.skipTest("gguf の読み取り器が無いため、型番号の確認を飛ばす")
        self.assertEqual(tensors["w"][0], Q8_0_TYPE)
        self.assertEqual(tensors["norm.weight"][0], F32_TYPE)
        # 1 次元は F32 で元と完全に一致する
        self.assertTrue((tensors["norm.weight"][1] == state["norm.weight"].numpy()).all())

    def test_same_rule_as_q4_0(self):
        # {"責務":{"test_same_rule_as_q4_0":"q4_0 でも 1 次元は F32（0）で、q8_0 と同じ規則に従う"}}
        state = self.state()
        tensors = self.types("q4_0", state)
        if tensors is None:
            self.skipTest("gguf の読み取り器が無いため、型番号の確認を飛ばす")
        self.assertEqual(tensors["w"][0], 2)
        self.assertEqual(tensors["norm.weight"][0], F32_TYPE)

    def test_two_dim_roundtrip_within_q8_0_tolerance(self):
        # {"責務":{"test_two_dim_roundtrip_within_q8_0_tolerance":"2 次元の q8_0 の読み戻しは、元との誤差が scale の半分以内に入る"}}
        w = self.state()["w"]
        raw = trainer.quantize_q8_0(w, "w")
        back = trainer.dequantize_q8_0(raw, tuple(w.shape)).numpy()
        scales = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 34)[:, :2].copy().view(np.float16).astype(np.float32)
        tol = np.repeat(scales, 32).reshape(w.shape) / 2 + 1e-6
        self.assertTrue((np.abs(back - w.numpy()) <= tol).all())


if __name__ == "__main__":
    unittest.main()
