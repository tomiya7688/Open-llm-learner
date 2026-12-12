#!/usr/bin/env python3
# GGUF の書き出しの対象 arch（llama）と、対象外 arch の理由付き拒否を確かめる試験（U721）。
# {"責務":{"GgufArchTest":"llama の書き出しと読み戻し、対象外 arch の理由付き拒否を確かめる"},
#  "処理":["小さな成果物を学習して書き出す","公式の読み取り器で項目・名前・次元・値を元の重みと照らす","対象外の arch は config.json を差し替えて拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

try:
    import gguf  # noqa: E402
except ImportError:
    gguf = None

D, HEADS, LAYERS = 16, 2, 2


# {"責務":{"train_small":"小さな成果物を学習で作る"},"引数":{"root":"作業フォルダ","arch":"構造","name":"成果物の名前"},"戻り値":"成果物のフォルダ（文字列）"}
def train_small(root, arch, name):
    rng = random.Random(0)
    words = ["".join(rng.choice("abcdefgh") for _ in range(rng.randint(2, 5))) for _ in range(40)]
    data = root / "c.txt"
    if not data.exists():
        data.write_text("".join(" ".join(rng.choice(words) for _ in range(6)) + ".\n" for _ in range(40)), encoding="utf-8")
    out = root / name
    trainer.train({"dataset": str(data), "out_dir": str(out), "arch": arch, "d_model": D, "n_head": HEADS,
                   "n_layer": LAYERS, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu", "vocab_merges": 8})
    return str(out)


class GgufArchTest(unittest.TestCase):
    def test_llama_round_trip(self):
        # {"責務":{"test_llama_round_trip":"llama を書き、項目・名前・形・値を読み戻して元の重みと照らす"}}
        if gguf is None:
            self.skipTest("gguf パッケージが無い")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            model = train_small(root, "llama", "l")
            res = trainer.export_gguf({"model_dir": model, "out_path": str(root / "l.gguf")})
            reader = gguf.GGUFReader(res["out_path"])
            self.assertEqual(int(reader.fields["llama.block_count"].parts[-1][0]), LAYERS)
            state = torch.load(Path(model) / "model.pt", map_location="cpu", weights_only=True)
            tensors = {t.name: t for t in reader.tensors}
            mapping = dict(trainer.llama_tensor_names(LAYERS))
            self.assertEqual(set(tensors), set(mapping.values()))
            for mine, theirs in mapping.items():
                want = state[mine]
                self.assertEqual(list(tensors[theirs].shape), list(reversed(want.shape)), theirs)
                self.assertTrue(torch.equal(torch.from_numpy(tensors[theirs].data.copy()).reshape(want.shape), want), theirs)

    def test_llama_still_writes(self):
        # {"責務":{"test_llama_still_writes":"従来の llama の書き出しが変わらず通る"}}
        if gguf is None:
            self.skipTest("gguf パッケージが無い")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            res = trainer.export_gguf({"model_dir": train_small(root, "llama", "l"), "out_path": str(root / "l.gguf")})
            arch = gguf.GGUFReader(res["out_path"]).fields["general.architecture"]
            self.assertEqual(bytes(arch.parts[arch.data[0]]).decode(), "llama")

    def test_unsupported_arch_rejected_with_reason(self):
        # {"責務":{"test_unsupported_arch_rejected_with_reason":"対象外の arch は理由付きの InputError にし、ファイルを作らない"}}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            base = train_small(root, "transformer", "t")
            for arch in ("transformer", "lstm", "gru", "hybrid", "moe", "unknown"):
                with self.subTest(arch=arch):
                    model = root / f"x_{arch}"
                    model.mkdir()
                    cfg = json.loads((Path(base) / "config.json").read_text(encoding="utf-8"))
                    cfg["arch"] = arch
                    (model / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
                    (model / "model.pt").write_bytes(b"")
                    out = root / f"{arch}.gguf"
                    with self.assertRaises(trainer.InputError) as cm:
                        trainer.export_gguf({"model_dir": str(model), "out_path": str(out)})
                    msg = str(cm.exception)
                    self.assertIn(arch, msg)
                    self.assertIn("arch が llama の成果物だけ", msg)
                    if arch in trainer.GGUF_UNSUPPORTED_ARCH:
                        self.assertIn(trainer.GGUF_UNSUPPORTED_ARCH[arch], msg)
                    self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
