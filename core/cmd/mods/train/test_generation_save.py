#!/usr/bin/env python3
# trainer の学習保存への世代つき保存の適用（U547）の試験。
# {"責務":{"GenerationSaveTest":"train の成果物が世代つきの組で保存され、再学習で古い世代が消え、従来の読込みも通ることを確かめる"},
#  "処理":["小さな学習を 2 回行う","config.json の generation と model-<世代>.pt を見る","resolve_model_pair と load_model で読む"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atomic_io  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "steps": 2}


class GenerationSaveTest(unittest.TestCase):
    # {"責務":{"GenerationSaveTest":"学習保存の世代を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"データと出力先を用意する"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.out = self.root / "out"

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _train(self, **kw):
        # {"責務":{"_train":"小さな学習を行う"},"引数":{"kw":"上書き"},"戻り値":{"result":"train の結果"}}
        return trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.out), **kw})

    def test_generation_files(self):
        # config.json に generation があり、その世代の重みと model.pt が同じ内容で残る
        self._train()
        cfg = json.loads((self.out / "config.json").read_text(encoding="utf-8"))
        gen = cfg["generation"]
        self.assertTrue((self.out / f"model-{gen}.pt").is_file())
        self.assertEqual((self.out / f"model-{gen}.pt").read_bytes(), (self.out / "model.pt").read_bytes())
        _, path = atomic_io.resolve_model_pair(str(self.out))
        self.assertEqual(Path(path).name, f"model-{gen}.pt")

    def test_retrain_replaces_old_generation(self):
        # 再学習すると古い世代の重みは消え、世代は 1 つだけ残る
        self._train()
        first = json.loads((self.out / "config.json").read_text(encoding="utf-8"))["generation"]
        self._train(seed=1)
        second = json.loads((self.out / "config.json").read_text(encoding="utf-8"))["generation"]
        self.assertNotEqual(first, second)
        self.assertEqual([p.name for p in self.out.glob("model-*.pt")], [f"model-{second}.pt"])

    def test_load_model_still_works(self):
        # 従来の読込み（load_model）が世代つきの成果物をそのまま読める
        self._train()
        model, cfg, _ = trainer.load_model(str(self.out), torch.device("cpu"))
        self.assertEqual(cfg["arch"], "transformer")
        self.assertIsNotNone(model)


if __name__ == "__main__":
    unittest.main()
