#!/usr/bin/env python3
# 学習の再開と LoRA の組み合わせの試験（U117）。途中の checkpoint から再開した結果が、一度の学習と同じ重みになることを確かめる。
# {"責務":{"ResumeLoraTest":"LoRA の対象を all にした学習を途中で再開しても、一度の学習と同じ成果物になり、構造の違いは拒否されることを確かめる"},
#  "処理":["テキストを一時フォルダに書く","一度の学習の成果物を作る","checkpoint を残して途中まで学習し、そこから再開する","二つの重みが一致することと、lora_target の違う再開が拒否されることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw",
        "lora_rank": 2, "lora_target": "all"}


class ResumeLoraTest(unittest.TestCase):
    # {"責務":{"ResumeLoraTest":"LoRA と再開の組み合わせ"},"処理":["各試験の学習を一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{}}

    def _train(self, root, name, **extra):
        # {"責務":{"_train":"指定の設定で学習し、成果物のフォルダを返す"},"引数":{"root":"フォルダ","name":"成果物の名前","extra":"上書きする設定"},"戻り値":"成果物のパス"}
        out = os.path.join(root, name)
        req = dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=out, **extra)
        trainer.train(req)
        return out

    def test_resumed_run_matches_fresh_run(self):
        # 途中（step 3）の checkpoint から再開した重みは、一度の学習（step 6）と一致する
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            fresh = self._train(root, "fresh", steps=6, checkpoint_every=0)
            # 一度目の学習で step 3 の checkpoint を残す（step 3 は途中の点）
            self._train(root, "resumed", steps=6, checkpoint_every=3)
            self.assertTrue(os.path.exists(os.path.join(root, "resumed", "checkpoint.pt")))
            resumed = self._train(root, "resumed", steps=6, checkpoint_every=0, resume=True)
            a = torch.load(os.path.join(fresh, "model.pt"), weights_only=False)
            b = torch.load(os.path.join(resumed, "model.pt"), weights_only=False)
            self.assertEqual(a.keys(), b.keys())
            for k in a:
                self.assertTrue(torch.allclose(a[k].float(), b[k].float(), atol=1e-6), k)

    def test_resume_with_other_lora_target_is_refused(self):
        # 再開するとき lora_target が違えば、構造が違うので INVALID_INPUT になる
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            self._train(root, "run", steps=6, checkpoint_every=3)
            with self.assertRaises(trainer.InputError):
                self._train(root, "run", steps=6, checkpoint_every=0, resume=True, lora_target="head")


if __name__ == "__main__":
    unittest.main()
