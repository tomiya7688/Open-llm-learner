#!/usr/bin/env python3
# 枝刈り（U262）の試験。割合どおりに 0 が増えること、表と正規化は変わらないこと、正本が変わらないこと、不正な入力の拒否を確かめる。
# {"責務":{"PruneTest":"枝刈りの 0 の割合・対象外の不変・正本の不変・入力の拒否を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","割合 0.5 で枝刈りし、0 の割合を見る","対象外の重みと正本が変わらないことを見る","不正な割合・同じ出力先を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


def _digest(path):
    # {"責務":{"_digest":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進"}}
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class PruneTest(unittest.TestCase):
    # {"責務":{"PruneTest":"枝刈りの試験"},"処理":["一時フォルダに成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータ、正本の成果物を作る"},"処理":["テキストを書く","学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        data = self.root / "d.txt"
        data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(data), "out_dir": str(self.src)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_zero_fraction_matches_ratio_and_others_are_kept(self):
        # 対象の線形層の 0 の割合は約 0.5、表と正規化は変わらない
        dst = self.root / "p50"
        res = prune.prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0.5})
        self.assertAlmostEqual(res["zero_fraction"], 0.5, delta=0.02)
        before = torch.load(self.src / "model.pt", map_location="cpu", weights_only=True)
        after = torch.load(dst / "model.pt", map_location="cpu", weights_only=True)
        for name in before:
            if not prune._eligible(name, before[name]):
                self.assertTrue(torch.equal(before[name], after[name]), name)

    def test_source_is_unchanged(self):
        # 枝刈りの後も正本の model.pt の内容（sha256）は変わらない
        before = _digest(self.src / "model.pt")
        prune.prune({"model_dir": str(self.src), "out_dir": str(self.root / "p30"), "ratio": 0.3})
        self.assertEqual(before, _digest(self.src / "model.pt"))

    def test_loss_delta_is_recorded_when_dataset_given(self):
        # データを渡すと、損失の差が記録に残る
        data = self.root / "d.txt"
        dst = self.root / "p20"
        res = prune.prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0.2, "dataset": str(data)})
        self.assertIn("loss_delta", res)
        self.assertTrue((dst / "quant.json").is_file())

    def test_refuses_bad_inputs(self):
        # 割合の範囲外・同じ出力先は拒否する
        for ratio in (0, -0.1, 0.95, True, "0.5"):
            with self.subTest(ratio=ratio), self.assertRaises(ValueError):
                prune.prune({"model_dir": str(self.src), "out_dir": str(self.root / "x"), "ratio": ratio})
        with self.assertRaises(ValueError):
            prune.prune({"model_dir": str(self.src), "out_dir": str(self.src), "ratio": 0.3})


if __name__ == "__main__":
    unittest.main()
