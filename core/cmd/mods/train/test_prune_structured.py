#!/usr/bin/env python3
# 構造化の枝刈り（U344）の試験。削ったチャネルの行と次の層の列が 0 になること、ratio 0 で変わらないこと、不正な割合の拒否、正本の不変を確かめる。
# {"責務":{"StructuredPruneTest":"構造化の枝刈りの行・列の 0、ratio 0 の不変、入力の拒否、正本と表の不変を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","割合 0.5 で構造化の枝刈りをし、削った行と列が 0 になるかを見る","ratio 0 で重みが変わらないことを見る","不正な割合を拒否し、正本と表が変わらないことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import math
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


class StructuredPruneTest(unittest.TestCase):
    # {"責務":{"StructuredPruneTest":"構造化の枝刈りの試験"},"処理":["一時フォルダに成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータ、正本の成果物を作る"},"処理":["テキストを書く","学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        data = self.root / "d.txt"
        data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(data), "out_dir": str(self.src)})
        self.state = torch.load(self.src / "model.pt", map_location="cpu", weights_only=True)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_pruned_rows_and_columns_are_zero(self):
        # 割合 0.5 で削ったチャネル（行）と、次の層の対応する列が 0 になり、残りは変わらない
        dst = self.root / "s50"
        res = prune.structured_prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0.5})
        after = torch.load(dst / "model.pt", map_location="cpu", weights_only=True)
        w1, b1 = after["blocks.0.linear1.weight"], after["blocks.0.linear1.bias"]
        w2 = after["blocks.0.linear2.weight"]
        n_ch = w1.shape[0]
        dropped = [i for i in range(n_ch) if bool((w1[i] == 0).all())]
        self.assertEqual(len(dropped), int(0.5 * n_ch))
        self.assertEqual(res["pruned_channels"], len(dropped))
        for i in dropped:
            self.assertTrue(bool((b1[i] == 0).all()), i)
            self.assertTrue(bool((w2[:, i] == 0).all()), i)
        kept = [i for i in range(n_ch) if i not in dropped]
        self.assertTrue(torch.equal(w1[kept], self.state["blocks.0.linear1.weight"][kept]))
        self.assertTrue(torch.equal(w2[:, kept], self.state["blocks.0.linear2.weight"][:, kept]))

    def test_drops_the_smallest_row_norms(self):
        # 削られたチャネルは、元の行の L2 ノルムが残ったチャネルより小さい
        dst = self.root / "norm"
        prune.structured_prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0.25})
        after = torch.load(dst / "model.pt", map_location="cpu", weights_only=True)
        w_src = self.state["blocks.0.linear1.weight"]
        norms = w_src.norm(dim=1)
        dropped = [i for i in range(w_src.shape[0]) if bool((after["blocks.0.linear1.weight"][i] == 0).all())]
        kept = [i for i in range(w_src.shape[0]) if i not in dropped]
        self.assertLess(float(norms[dropped].max()), float(norms[kept].min()))

    def test_ratio_zero_keeps_weights(self):
        # ratio 0 では何も削らず、全ての重みが元と同じになる
        dst = self.root / "s0"
        res = prune.structured_prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0})
        self.assertEqual(res["pruned_channels"], 0)
        after = torch.load(dst / "model.pt", map_location="cpu", weights_only=True)
        for name in self.state:
            self.assertTrue(torch.equal(self.state[name], after[name]), name)
        self.assertTrue((dst / "quant.json").is_file())

    def test_other_weights_and_source_are_kept(self):
        # 表と正規化は変わらず、正本の model.pt の sha256 も変わらない
        before = _digest(self.src / "model.pt")
        dst = self.root / "s30"
        prune.structured_prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0.3})
        after = torch.load(dst / "model.pt", map_location="cpu", weights_only=True)
        for name in self.state:
            if name.startswith(("tok.", "pos.", "head.", "norm")) or "norm" in name:
                self.assertTrue(torch.equal(self.state[name], after[name]), name)
        self.assertEqual(before, _digest(self.src / "model.pt"))
        record = json.loads((dst / "quant.json").read_text(encoding="utf-8"))
        self.assertEqual(record["method"], "structured")

    def test_refuses_bad_ratio_and_same_dir(self):
        # 範囲外・数値でない割合と、正本と同じ出力先は ValueError
        for ratio in (-0.1, 0.95, True, "0.5", None, math.nan, math.inf):
            with self.subTest(ratio=ratio), self.assertRaises(ValueError):
                prune.structured_prune({"model_dir": str(self.src), "out_dir": str(self.root / "x"), "ratio": ratio})
        with self.assertRaises(ValueError):
            prune.structured_prune({"model_dir": str(self.src), "out_dir": str(self.src), "ratio": 0.3})


if __name__ == "__main__":
    unittest.main()
