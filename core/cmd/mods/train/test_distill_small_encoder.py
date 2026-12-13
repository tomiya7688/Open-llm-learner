#!/usr/bin/env python3
# 蒸留の生徒 small_encoder（U816）の試験。
# {"責務":{"DistillSmallEncoderTest":"small_encoder の蒸留・出力の形・未知の種類の拒否・gru の再現性を確かめる"},
#  "処理":["小さな教師を学習する","small_encoder を蒸留する","形と損失を見る","未知の種類を拒否する","gru を同じ設定で 2 回流して一致を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 30}


class DistillSmallEncoderTest(unittest.TestCase):
    # {"責務":{"DistillSmallEncoderTest":"small_encoder の生徒の試験"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに教師とデータを作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.teacher = self.root / "teacher"
        trainer.train({**TEACHER, "dataset": str(self.data), "out_dir": str(self.teacher)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _run(self, arch, name):
        # {"責務":{"_run":"指定の種類の生徒を蒸留する"},"引数":{"arch":"種類","name":"出力フォルダ名"},"戻り値":{"res":"蒸留の結果"}}
        return distill.distill({"teacher_dir": str(self.teacher), "out_dir": str(self.root / name),
                                "dataset": str(self.data), "arch": arch, "d_model": 16, "n_layer": 1,
                                "n_head": 2, "context": 16, "steps": 20, "lr": 0.01, "seed": 0, "device": "cpu"})

    def test_small_encoder_distills(self):
        # {"責務":{"test_small_encoder_distills":"small_encoder で蒸留が走り、損失が有限で下がることを見る"},"引数":[],"戻り値":[]}
        res = self._run("small_encoder", "se")
        self.assertTrue(all(torch.isfinite(torch.tensor(res[k])) for k in ("teacher_loss", "student_loss_before", "student_loss")))
        self.assertLess(res["student_loss"], res["student_loss_before"])
        self.assertTrue((self.root / "se" / "model.pt").is_file())

    def test_output_shape_matches_existing(self):
        # {"責務":{"test_output_shape_matches_existing":"生徒の出力の形が既存（gru）と同じことを見る"},"引数":[],"戻り値":[]}
        cfg = {"arch": "small_encoder", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16, "vocab_merges": 0}
        x = torch.tensor([[1, 2, 3, 4, 5]])
        shapes = []
        for kind in ("small_encoder", "gru"):
            m = distill._make_student({**cfg, "arch": kind})
            with torch.no_grad():
                shapes.append(tuple(m(x).shape))
        self.assertEqual(shapes[0], shapes[1])
        self.assertEqual(shapes[0], (1, 5, trainer.VOCAB))

    def test_unknown_kind_rejected(self):
        # {"責務":{"test_unknown_kind_rejected":"未知の種類を拒否することを見る"},"引数":[],"戻り値":[]}
        with self.assertRaises(trainer.InputError):
            self._run("small_encoder_x", "bad")
        with self.assertRaises(ValueError):
            distill._make_student({"arch": "nope", "d_model": 16})

    def test_gru_unchanged(self):
        # {"責務":{"test_gru_unchanged":"gru が同じ設定で同じ結果になり、生成の経路が既存どおりなことを見る"},"引数":[],"戻り値":[]}
        a = self._run("gru", "g1")
        b = self._run("gru", "g2")
        self.assertEqual(a, b)
        self.assertEqual(type(distill._make_student({"arch": "gru", "d_model": 16, "n_layer": 1, "n_head": 2,
                                                     "context": 16, "vocab_merges": 0})).__name__,
                         type(trainer.make_model({"arch": "gru", "d_model": 16, "n_layer": 1, "n_head": 2,
                                                  "context": 16, "vocab_merges": 0})).__name__)


if __name__ == "__main__":
    unittest.main()
