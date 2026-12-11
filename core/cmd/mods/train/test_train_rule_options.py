#!/usr/bin/env python3
# 学習規則の設定（weight_decay・grad_clip・label_smoothing。U459）の試験。
# {"責務":{"module":"既定が従来（重み減衰 0.01・勾配の上限 1.0・平滑化なし）と同じ結果になること、範囲外の拒否、各設定の効きを確かめる"},
#  "処理":["settings() の既定と検査を確かめる","make_optimizer の重み減衰を確かめる","小さな学習で既定と明示した従来値の重みが一致することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけを書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8, "steps": 6,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu"}


class TrainRuleOptionsTest(unittest.TestCase):
    # {"責務":{"TrainRuleOptionsTest":"学習規則の設定"},"副作用":{"ファイル":"一時フォルダ"}}
    def test_defaults_are_previous_values(self):
        cfg = trainer.settings({})
        self.assertIsNone(cfg["weight_decay"])  # None は従来値（adamw 0.01・sgd 0）
        self.assertEqual(cfg["grad_clip"], 1.0)
        self.assertEqual(cfg["label_smoothing"], 0.0)
        opt = trainer.make_optimizer([torch.nn.Parameter(torch.zeros(1))], cfg)
        self.assertEqual(opt.param_groups[0]["weight_decay"], 0.01)
        sgd = trainer.make_optimizer([torch.nn.Parameter(torch.zeros(1))], trainer.settings({"method": "sgd"}))
        self.assertEqual(sgd.param_groups[0]["weight_decay"], 0)

    def test_weight_decay_is_applied(self):
        p = [torch.nn.Parameter(torch.zeros(1))]
        self.assertEqual(trainer.make_optimizer(p, trainer.settings({"weight_decay": 0.1}))
                         .param_groups[0]["weight_decay"], 0.1)
        self.assertEqual(trainer.make_optimizer(p, trainer.settings({"weight_decay": 0}))
                         .param_groups[0]["weight_decay"], 0.0)
        self.assertEqual(trainer.make_optimizer(p, trainer.settings({"method": "sgd", "weight_decay": 0.2}))
                         .param_groups[0]["weight_decay"], 0.2)

    def test_accepts_edges(self):
        cfg = trainer.settings({"weight_decay": 1, "grad_clip": 0, "label_smoothing": 0.99})
        self.assertEqual((cfg["weight_decay"], cfg["grad_clip"], cfg["label_smoothing"]), (1, 0, 0.99))

    def test_rejects_out_of_range(self):
        for bad in ({"weight_decay": -0.1}, {"weight_decay": 1.5}, {"weight_decay": "0.1"}, {"weight_decay": True},
                    {"weight_decay": float("nan")}, {"grad_clip": -1}, {"grad_clip": float("inf")},
                    {"grad_clip": "1"}, {"grad_clip": None}, {"label_smoothing": -0.1}, {"label_smoothing": 1},
                    {"label_smoothing": float("nan")}, {"label_smoothing": None}):
            with self.assertRaises(trainer.InputError, msg=str(bad)):
                trainer.settings(bad)

    def _weights(self, root, name, **extra):
        # {"責務":{"_weights":"指定の設定で学習し、重みを返す"},"戻り値":"state_dict"}
        out = os.path.join(root, name)
        res = trainer.train(dict(BASE, dataset=os.path.join(root, "d.txt"), out_dir=out, **extra))
        return torch.load(os.path.join(out, "model.pt"), weights_only=False), res

    def test_default_training_equals_explicit_previous_values(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "d.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            a, _ = self._weights(root, "a")
            b, _ = self._weights(root, "b", weight_decay=0.01, grad_clip=1.0, label_smoothing=0.0)
            for k in a:
                self.assertTrue(torch.equal(a[k], b[k]), k)

    def test_options_change_training(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "d.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            a, ra = self._weights(root, "a")
            for name, extra in (("ls", {"label_smoothing": 0.2}), ("gc", {"grad_clip": 0.01}),
                                ("nc", {"grad_clip": 0}), ("wd", {"weight_decay": 0.5})):
                w, _ = self._weights(root, name, **extra)
                self.assertTrue(any(not torch.equal(a[k], w[k]) for k in a), name)


if __name__ == "__main__":
    unittest.main()
