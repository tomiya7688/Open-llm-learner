#!/usr/bin/env python3
# GGUF への Q4_0 の書き出し（U471）の試験。
# {"責務":{"Q40ExportTest":"GGUF_DTYPES の q4_0・型番号・1 次元の F32・書き出した重みの読み戻し誤差・拒否・export_gguf の選択・llama.cpp が無い時の「未確認」を確かめる"},
#  "処理":["小さな重みを q4_0 で書き、gguf の読み取り器（無ければ自前の解析）で読み戻す","元の重みとの誤差が量子化の許容（scale 以内）に入るか見る","export_gguf に dtype=q4_0 を渡して書けるか見る","check_llama_cpp.py が llama.cpp 無しで成功扱いにならないか見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import subprocess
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

CHECK = HERE.parents[3] / "tools" / "cloud" / "check_llama_cpp.py"


class Q40ExportTest(unittest.TestCase):
    # {"責務":{"state":"2 次元の重みと 1 次元の重み（正規化相当）を持つ小さな状態を作る"},"戻り値":{"state":"名前→テンソル"}}
    def state(self):
        g = torch.Generator().manual_seed(1)
        return {"w": torch.randn(4, 64, generator=g), "norm.weight": torch.rand(64, generator=g) + 0.5}

    # {"責務":{"write":"q4_0 で GGUF に書き、バイト列とサイズを返す"},"引数":{"state":"重み","fn":"書いたファイルのパスを受け取って読み戻す関数（一時フォルダが消える前に呼ぶ。省略可）"},"戻り値":{"result":"(ファイルのバイト列, 書いたサイズ, fn の結果)"}}
    def write(self, state, fn=None):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.gguf"
            size = trainer.write_gguf(str(path), state, {"general.architecture": "x"}, dtype="q4_0")
            data = path.read_bytes()
            got = fn(path) if fn else None
        return data, size, got

    def test_dtype_registered(self):
        # {"責務":{"test_dtype_registered":"GGUF_DTYPES に q4_0 が ggml の型番号 2 で入る"}}
        self.assertEqual(trainer.GGUF_DTYPES["q4_0"][0], 2)
        self.assertEqual(trainer.GGUF_DTYPES["q4_0"][0], quantize.Q4_0_TYPE_ID)

    def test_roundtrip_error_within_quantization_tolerance(self):
        # {"責務":{"test_roundtrip_error_within_quantization_tolerance":"書いた重みを読み戻し、元との誤差がブロックの scale 以内（Q4_0 の許容）に入る。1 次元は F32 で完全一致"}}
        state = self.state()

        def read(path):
            reader = gguf.GGUFReader(str(path))
            return {t.name: t for t in reader.tensors}

        data, size, tensors = self.write(state, read if gguf else None)
        self.assertEqual(size, len(data))
        w = state["w"]
        raw = quantize.quantize_q4_0(w)
        self.assertEqual(len(raw), 4 * 64 // 32 * 18)
        self.assertIn(raw, data)  # 書いた重みのバイト列は quantize_q4_0 の結果そのもの
        back = quantize.dequantize_q4_0(raw, tuple(w.shape))
        scales = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 18)[:, :2].copy().view(np.float16).astype(np.float32)
        tol = np.abs(scales).reshape(4, 64 // 32, 1)  # 誤差は scale の 1 倍以内（最大要素の側は 1.5 倍に丸める余地は無い）
        err = (back - w).abs().numpy().reshape(4, 64 // 32, 32)
        self.assertTrue((err <= tol + 1e-6).all(), float(err.max()))
        self.assertLess(float(err.max()), float(np.abs(w.numpy()).max()) / 8 + 1e-6)
        if gguf is not None:
            self.assertEqual(int(tensors["w"].tensor_type), 2)
            self.assertEqual(int(tensors["norm.weight"].tensor_type), 0)  # 1 次元は F32 のまま
            self.assertEqual(list(tensors["w"].shape), [64, 4])
            self.assertTrue((tensors["norm.weight"].data == state["norm.weight"].numpy()).all())
            self.assertEqual(bytes(tensors["w"].data.tobytes()), raw)
            deq = gguf.quants.dequantize(tensors["w"].data, gguf.GGMLQuantizationType.Q4_0)  # 公式の復元と自前の復元が一致
            self.assertTrue(np.allclose(deq.reshape(4, 64), back.numpy(), atol=1e-6))

    def test_smaller_than_q8_and_f16(self):
        # {"責務":{"test_smaller_than_q8_and_f16":"q4_0 のファイルは q8_0 と f16 より小さい"}}
        state = {"w": torch.randn(8, 64)}
        sizes = {}
        with tempfile.TemporaryDirectory() as d:
            for dt in ("f16", "q8_0", "q4_0"):
                sizes[dt] = trainer.write_gguf(str(Path(d) / f"{dt}.gguf"), state, {"general.architecture": "x"}, dtype=dt)
        self.assertLess(sizes["q4_0"], sizes["q8_0"])
        self.assertLess(sizes["q8_0"], sizes["f16"])

    def test_non_multiple_of_32_is_input_error(self):
        # {"責務":{"test_non_multiple_of_32_is_input_error":"2 次元で要素数が 32 の倍数でない時は入力の誤り（ValueError ではなく InputError）"}}
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(trainer.InputError):
                trainer.write_gguf(str(Path(d) / "x.gguf"), {"w": torch.zeros(3, 5)}, {"general.architecture": "x"}, dtype="q4_0")
            with self.assertRaises(trainer.InputError):
                trainer.write_gguf(str(Path(d) / "y.gguf"), {"w": torch.zeros(2, 2)}, {"general.architecture": "x"}, dtype="q5_0")

    def test_export_gguf_selects_q4_0(self):
        # {"責務":{"test_export_gguf_selects_q4_0":"export_gguf に dtype=q4_0 を渡すと、2 次元の重みが Q4_0・1 次元が F32 で書かれ、f32 より小さい"}}
        import random
        rng = random.Random(0)
        words = ["".join(rng.choice("abcdefgh") for _ in range(rng.randint(2, 5))) for _ in range(60)]
        text = "".join(" ".join(rng.choice(words) for _ in range(6)) + ".\n" for _ in range(60))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "c.txt").write_text(text, encoding="utf-8")
            trainer.train({"dataset": str(root / "c.txt"), "out_dir": str(root / "o"), "arch": "llama", "d_model": 32,
                           "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu",
                           "vocab_merges": 8})
            r32 = trainer.export_gguf({"model_dir": str(root / "o"), "out_path": str(root / "a.gguf")})
            r4 = trainer.export_gguf({"model_dir": str(root / "o"), "out_path": str(root / "b.gguf"), "dtype": "q4_0"})
            self.assertLess(r4["bytes"], r32["bytes"])
            with self.assertRaises(trainer.InputError):
                trainer.export_gguf({"model_dir": str(root / "o"), "out_path": str(root / "c.gguf"), "dtype": "q3"})
            if gguf is not None:
                types = {t.name: int(t.tensor_type) for t in gguf.GGUFReader(str(root / "b.gguf")).tensors}
                self.assertEqual(types["blk.0.attn_q.weight"], 2)
                self.assertEqual(types["token_embd.weight"], 2)
                self.assertEqual(types["output_norm.weight"], 0)

    def test_check_llama_cpp_reports_unconfirmed_without_llama_cpp(self):
        # {"責務":{"test_check_llama_cpp_reports_unconfirmed_without_llama_cpp":"llama.cpp が無い時、検査は省略して成功にせず「未確認」と終了コード 2 を返す"}}
        with tempfile.TemporaryDirectory() as d:
            env = {"PATH": "/usr/bin:/bin"}  # LLAMA_CPP_BIN を持たせない
            for extra in ([], ["--llama-bin", str(Path(d) / "none")]):
                p = subprocess.run([sys.executable, str(CHECK), "--dtype", "q4_0", *extra], capture_output=True, text=True, env=env)
                self.assertEqual(p.returncode, 2, p.stderr)
                self.assertIn("未確認", p.stderr)


if __name__ == "__main__":
    unittest.main()
