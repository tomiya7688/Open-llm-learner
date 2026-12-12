#!/usr/bin/env python3
# 蒸留で作った SSM の生徒を trainer.load_model で読み直す試験（U682）。
# {"責務":{"DistillSsmLoadTest":"蒸留した SSM の生徒を保存し、load_model で読め、forward が通り、保存前と同じ出力になることを確かめる"},
#  "処理":["小さな教師を学習し、SSM の生徒を蒸留する","load_model で読み直す","forward の形と、保存前の重みとの一致を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import ssm  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 30}


class DistillSsmLoadTest(unittest.TestCase):
    # {"責務":{"DistillSsmLoadTest":"SSM の生徒の保存と読み直しの試験"},"引数":[],"戻り値":[]}

    def test_saved_ssm_student_loads_and_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "d.txt"
            data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
            trainer.train({**TEACHER, "dataset": str(data), "out_dir": str(root / "t")})
            distill.distill({"teacher_dir": str(root / "t"), "out_dir": str(root / "s"), "dataset": str(data),
                             "arch": "ssm", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16,
                             "steps": 20, "lr": 0.01, "seed": 0, "device": "cpu"})
            model, cfg, _ = trainer.load_model(str(root / "s"), "cpu")
            self.assertIsInstance(model, ssm.SSM)
            self.assertEqual(cfg["arch"], "ssm")
            x = torch.tensor([[1, 2, 3, 4]])
            with torch.no_grad():
                out = model(x)
            self.assertEqual(tuple(out.shape), (1, 4, trainer.VOCAB + cfg["vocab_merges"]))
            saved = torch.load(root / "s" / "model.pt", map_location="cpu", weights_only=True)
            for k, v in model.state_dict().items():
                self.assertTrue(torch.equal(v, saved[k]), k)  # 保存前と同じ重み


if __name__ == "__main__":
    unittest.main()
