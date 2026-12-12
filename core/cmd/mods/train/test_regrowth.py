#!/usr/bin/env python3
# Regrowth 段（U659）の試験。親が変わらないこと、adapter だけが学習されること、親が無い・arch 不一致の拒否を確かめる。
# {"責務":{"RegrowthTest":"親の不変・adapter だけの学習・記録の中身・不正入力の拒否・OPS 登録を確かめる"},
#  "処理":["小さな神経を学習して枝刈りし、親にする","regrowth を実行して親のハッシュと adapter を見る","親が無い・arch 不一致・不正な rank を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import regrowth  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


# {"責務":{"_digest":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進"}}
def _digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class RegrowthTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに、学習して枝刈りした親を作る"},"引数":[],"戻り値":[]}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(src)})
        self.parent = self.root / "pruned"
        prune.prune({"model_dir": str(src), "out_dir": str(self.parent), "ratio": 0.5})

    # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
    def tearDown(self):
        self._tmp.cleanup()

    # {"責務":{"_req":"試験用の入力を作る"},"引数":{"name":"出力名","extra":"追加"},"戻り値":{"req":"辞書"}}
    def _req(self, name="out", **extra):
        return {"model_dir": str(self.parent), "out_dir": str(self.root / name), "dataset": str(self.data), **extra}

    def test_parent_unchanged_and_only_adapter_trained(self):
        # 親のファイルは変わらず、成果物は adapter だけを持ち、記録に親の参照と rank が入る
        before = {p.name: _digest(p) for p in self.parent.iterdir()}
        res = regrowth.regrow(self._req(rank=3, steps=4))
        self.assertEqual({p.name: _digest(p) for p in self.parent.iterdir()}, before)
        self.assertEqual(res["parent_sha256"], before["model.pt"])
        adapter = torch.load(self.root / "out" / "adapter.pt", weights_only=True)
        self.assertTrue(adapter and all("lora_" in k for k in adapter))
        self.assertEqual(sum(v.numel() for v in adapter.values()), res["adapter_params"])
        self.assertTrue(any(v.shape[0] == 3 or v.shape[1] == 3 for v in adapter.values()))
        self.assertTrue(any(v.abs().sum() > 0 for k, v in adapter.items() if k.endswith("lora_b")))
        rec = json.loads((self.root / "out" / "regrowth.json").read_text(encoding="utf-8"))
        self.assertEqual(rec["rank"], 3)
        self.assertEqual(rec["parent"]["sha256"], before["model.pt"])
        self.assertEqual(rec["parent"]["config"]["arch"], "transformer")
        self.assertEqual(rec["parent"]["prune_format"], prune.PRUNE_FORMAT)
        self.assertFalse((self.root / "out" / "model.pt").exists())

    def test_trainable_params_are_adapter_only(self):
        # 学習対象の重みは adapter（lora_）だけで、親の重みは固定される
        model, _, _ = trainer.load_model(str(self.parent), "cpu")
        trainer.apply_lora(model, 2, "all")
        names = [n for n, p in model.named_parameters() if p.requires_grad]
        self.assertTrue(names and all("lora_" in n for n in names))
        res = regrowth.regrow(self._req("all", lora_target="all", steps=2))
        self.assertGreater(res["adapter_params"], 0)

    def test_refuses_missing_parent_and_arch_mismatch(self):
        # 親が無い・重みが無い・arch 不一致は ValueError
        with self.assertRaises(ValueError):
            regrowth.regrow({**self._req(), "model_dir": str(self.root / "none")})
        empty = self.root / "empty"
        empty.mkdir()
        with self.assertRaises(ValueError):
            regrowth.regrow({**self._req(), "model_dir": str(empty)})
        with self.assertRaises(ValueError):
            regrowth.regrow(self._req(arch="llama"))
        self.assertFalse((self.root / "out").exists())

    def test_refuses_bad_inputs(self):
        # 不正な rank・steps・出力先・dataset 無しは拒否する
        for extra in ({"rank": 0}, {"rank": True}, {"rank": 99}, {"steps": -1}, {"lora_target": "x"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                regrowth.regrow(self._req(**extra))
        with self.assertRaises(ValueError):
            regrowth.regrow({**self._req(), "out_dir": str(self.parent)})
        with self.assertRaises(ValueError):
            regrowth.regrow({k: v for k, v in self._req().items() if k != "dataset"})

    def test_registered_in_ops(self):
        # OPS に regrowth が登録されている
        self.assertIs(trainer.OPS["regrowth"], regrowth.regrow)


if __name__ == "__main__":
    unittest.main()
