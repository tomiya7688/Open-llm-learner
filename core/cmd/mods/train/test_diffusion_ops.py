#!/usr/bin/env python3
# テキスト拡散の操作（diffusion_train・diffusion_generate）の試験（U923）。登録・保存と生成・入力の拒否・GGUF の拒否を確かめる。
# {"責務":{"DiffusionOpsTest":"2 つの操作の登録、保存と読込み、生成の長さ、入力の拒否、GGUF の拒否を小さい入力で確かめる"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ（終了時に消す）"}}
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

V = 12
CONTEXT = 8
TRAIN = {"vocab": V, "d_model": 16, "n_layer": 1, "n_head": 2, "context": CONTEXT, "steps": 3, "seed": 0}


class DiffusionOpsTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと、範囲内の小さな学習の列を作る"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.out = self.root / "diff"
        self.tokens = [[i % V for i in range(CONTEXT)] for _ in range(4)]

    # {"責務":{"tearDown":"一時フォルダを消す"}}
    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":{"train_req":"学習の要求を作る（上書きの項目を後から足せる）"},"引数":{"over":"上書きする項目"},"戻り値":"要求の辞書"}
    def train_req(self, **over):
        return {**TRAIN, "out_dir": str(self.out), "tokens": self.tokens, **over}

    # {"責務":{"trained":"学習の操作を一度実行し、結果を返す"},"戻り値":"diffusion_train の結果"}
    def trained(self):
        return trainer.OPS["diffusion_train"](self.train_req())

    # {"責務":{"test_ops_registered":"2 つの操作が trainer.OPS と main.go の表に載っている"}}
    def test_ops_registered(self):
        self.assertIn("diffusion_train", trainer.OPS)
        self.assertIn("diffusion_generate", trainer.OPS)
        src = (Path(__file__).resolve().parent / "main.go").read_text(encoding="utf-8")
        for op in ("diffusion_train", "diffusion_generate"):
            self.assertIn(f'handler("{op}")', src)

    # {"責務":{"test_train_saves_artifact":"学習の操作が model.pt と arch が diffusion の config.json を out_dir に保存する"}}
    def test_train_saves_artifact(self):
        res = self.trained()
        self.assertEqual(res["arch"], "diffusion")
        self.assertTrue(math.isfinite(res["last_loss"]))
        self.assertTrue((self.out / "model.pt").is_file())
        cfg = json.loads((self.out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["arch"], "diffusion")
        self.assertEqual(cfg["vocab"], V)
        torch.load(self.out / "model.pt", map_location="cpu", weights_only=True)  # 重みは読めること

    # {"責務":{"test_generate_length":"生成の操作が要求の長さの語の列を返し、語は MASK を含まない"}}
    def test_generate_length(self):
        self.trained()
        for length, steps in ((8, 1), (5, 5), (3, 2)):
            with self.subTest(length=length, steps=steps):
                res = trainer.OPS["diffusion_generate"]({"model_dir": str(self.out), "length": length, "steps": steps, "vocab": V})
                self.assertEqual(len(res["ids"]), length)
                self.assertTrue(all(0 <= i < V for i in res["ids"]))

    # {"責務":{"test_generate_deterministic":"同じ成果物と入力なら生成の結果が同じ"}}
    def test_generate_deterministic(self):
        self.trained()
        req = {"model_dir": str(self.out), "length": 6, "steps": 3, "vocab": V}
        self.assertEqual(trainer.OPS["diffusion_generate"](req), trainer.OPS["diffusion_generate"](req))

    # {"責務":{"test_bad_train_inputs_rejected":"学習の不正な入力が InputError で拒否される"}}
    def test_bad_train_inputs_rejected(self):
        bad = [
            {"out_dir": str(self.out)},  # vocab と tokens の欠落
            self.train_req(tokens=[[V] * CONTEXT]),  # 語彙の範囲外
            self.train_req(tokens=[[0] * (CONTEXT + 1)]),  # 文脈長の超過
            self.train_req(tokens=[[0, 1], [0]]),  # 列の長さが揃わない
            self.train_req(tokens=[[0.5] * 4]),  # 整数でない
            self.train_req(tokens=[[True] * 4]),  # bool は整数として拒否
            self.train_req(out_dir=""),
            self.train_req(d_model=15, n_head=2),  # n_head で割り切れない
            self.train_req(steps=0),
            self.train_req(lr=True),
        ]
        for req in bad:
            with self.subTest(req=repr(req)[:60]):
                with self.assertRaises(trainer.InputError):
                    trainer.OPS["diffusion_train"](req)
        with self.assertRaises(trainer.InputError):
            trainer.OPS["diffusion_train"]([1, 2])  # 辞書でない要求
        with self.assertRaises(trainer.InputError):
            trainer.OPS["diffusion_train"]({})

    # {"責務":{"test_bad_generate_inputs_rejected":"生成の不正な入力・成果物の不一致が InputError で拒否される"}}
    def test_bad_generate_inputs_rejected(self):
        self.trained()
        md = str(self.out)
        bad = [
            {"model_dir": md, "length": 0, "steps": 1, "vocab": V},
            {"model_dir": md, "length": CONTEXT + 1, "steps": 1, "vocab": V},  # 文脈長の超過
            {"model_dir": md, "length": 3, "steps": 5, "vocab": V},  # steps が length を超える
            {"model_dir": md, "length": 3, "steps": 1, "vocab": V + 1},  # 成果物と語彙が違う
            {"model_dir": str(self.root / "none"), "length": 3, "steps": 1, "vocab": V},
            {"model_dir": ""},
        ]
        for req in bad:
            with self.subTest(req=repr(req)[:60]):
                with self.assertRaises(trainer.InputError):
                    trainer.OPS["diffusion_generate"](req)
        # arch が diffusion でない成果物は読まずに拒否する
        other = self.root / "other"
        other.mkdir()
        (other / "config.json").write_text(json.dumps({"arch": "transformer"}), encoding="utf-8")
        (other / "model.pt").write_bytes(b"")
        with self.assertRaises(trainer.InputError):
            trainer.OPS["diffusion_generate"]({"model_dir": str(other), "length": 3, "steps": 1, "vocab": V})
        with self.assertRaises(trainer.InputError):
            trainer.OPS["diffusion_generate"]({})

    # {"責務":{"test_gguf_export_refused":"拡散の成果物の GGUF 書き出しは理由つきで拒否され、ファイルを作らない"}}
    def test_gguf_export_refused(self):
        self.trained()
        out = self.root / "o.gguf"
        with self.assertRaises(trainer.InputError) as cm:
            trainer.export_gguf({"model_dir": str(self.out), "out_path": str(out)})
        self.assertIn("diffusion", str(cm.exception))
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
