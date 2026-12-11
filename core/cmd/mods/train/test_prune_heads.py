#!/usr/bin/env python3
# 構造化の枝刈りの拡張（U526）の試験。注意の頭の剪定と、活性化の重要度を確かめる。
# {"責務":{"PruneHeadsTest":"頭の剪定で qkv の行と proj の列が 0 になること、既定の不変、活性化の指標、入力の拒否を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","head_ratio 0.5 で頭の行・列が 0 になるかを見る","既定の入力で従来と同じ重みになることを見る","importance=activation の動作と不正な入力の拒否を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 4, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class PruneHeadsTest(unittest.TestCase):
    # {"責務":{"PruneHeadsTest":"頭の剪定の試験"},"処理":["一時フォルダに成果物を作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"データと正本の成果物を作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.src)})
        self.state = torch.load(self.src / "model.pt", map_location="cpu", weights_only=True)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _run(self, name, **kw):
        # {"責務":{"_run":"structured_prune を実行し、結果と派生の重みを返す"},"引数":{"name":"出力名","kw":"追加の入力"},"戻り値":{"res":"結果","state":"派生の重み"}}
        dst = self.root / name
        res = prune.structured_prune({"model_dir": str(self.src), "out_dir": str(dst), "ratio": 0, **kw})
        return res, torch.load(dst / "model.pt", map_location="cpu", weights_only=True)

    def _zero_heads(self, state):
        # {"責務":{"_zero_heads":"qkv の行が全て 0 の頭の番号を返す"},"引数":{"state":"重み"},"戻り値":{"heads":"番号の集合"}}
        w = state["blocks.0.qkv.weight"]
        d, hd = 32, 8
        return {h for h in range(4) if all(not w[p * d + h * hd:p * d + (h + 1) * hd].any() for p in range(3))}

    def test_head_rows_and_proj_columns_are_zero(self):
        # 頭を半分削ると、該当の qkv の行・バイアス・proj の列が 0 になる
        res, st = self._run("h", head_ratio=0.5)
        self.assertEqual((res["pruned_heads"], res["total_heads"]), (2, 4))
        dead = self._zero_heads(st)
        self.assertEqual(len(dead), 2)
        for h in dead:
            self.assertFalse(st["blocks.0.proj.weight"][:, h * 8:(h + 1) * 8].any())
            for p in range(3):
                self.assertFalse(st["blocks.0.qkv.bias"][p * 32 + h * 8:p * 32 + (h + 1) * 8].any())

    def test_default_unchanged(self):
        # head_ratio 0・importance norm の既定では、重みが元と同じ
        res, st = self._run("d")
        self.assertEqual(res["pruned_heads"], 0)
        for k, v in self.state.items():
            self.assertTrue(torch.equal(v, st[k]), k)

    def test_activation_importance(self):
        # 活性化の指標でも指定した数の頭とチャネルを削る
        res, st = self._run("a", ratio=0.25, head_ratio=0.25, importance="activation", dataset=str(self.data))
        self.assertEqual(res["pruned_heads"], 1)
        self.assertEqual(res["pruned_channels"], 32)
        self.assertEqual(len(self._zero_heads(st)), 1)

    def test_rejects_bad_input(self):
        # 不正な指標・割合・データの無い activation を拒否する
        with self.assertRaises(ValueError):
            self._run("x1", importance="foo")
        with self.assertRaises(ValueError):
            self._run("x2", head_ratio=1.5)
        with self.assertRaises(ValueError):
            self._run("x3", head_ratio=True)
        with self.assertRaises(ValueError):
            self._run("x4", importance="activation")


if __name__ == "__main__":
    unittest.main()
