#!/usr/bin/env python3
# 蒸留の生徒の種類（U658）の試験。RNN と SSM の生徒が教師から学習して評価でき、未知の種類を拒否することを確かめる。
# {"責務":{"DistillStudentsTest":"gru・lstm・ssm の生徒の蒸留と、未知の種類の拒否を確かめる"},
#  "処理":["小さな教師を学習する","各種類の生徒を蒸留する","損失の低下と成果物を見る","未知の種類を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 40}


class DistillStudentsTest(unittest.TestCase):
    # {"責務":{"DistillStudentsTest":"生徒の種類ごとの蒸留の試験"},"引数":[],"戻り値":[]}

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

    def _run(self, arch):
        # {"責務":{"_run":"指定の種類の生徒を小さな設定で蒸留する"},"引数":{"arch":"生徒の種類"},"戻り値":{"res":"蒸留の結果"}}
        return distill.distill({"teacher_dir": str(self.teacher), "out_dir": str(self.root / ("s_" + arch)),
                                "dataset": str(self.data), "arch": arch, "d_model": 16, "n_layer": 1,
                                "n_head": 2, "context": 16, "steps": 60, "lr": 0.01, "seed": 0, "device": "cpu"})

    def _check_student(self, arch):
        # {"責務":{"_check_student":"生徒の損失が有限で下がり、成果物の種類が合うことを確かめる"},"引数":{"arch":"生徒の種類"},"戻り値":[]}
        res = self._run(arch)
        self.assertTrue(math.isfinite(res["student_loss"]))
        self.assertLess(res["student_loss"], res["student_loss_before"])
        cfg = json.loads((self.root / ("s_" + arch) / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["arch"], arch)
        self.assertTrue((self.root / ("s_" + arch) / "model.pt").is_file())

    def test_rnn_students(self):
        # (a) GRU と LSTM の生徒が教師の出力から学習し、評価できる
        for arch in ("gru", "lstm"):
            with self.subTest(arch=arch):
                self._check_student(arch)

    def test_ssm_student(self):
        # (b) SSM の生徒も同様に学習・評価できる
        self._check_student("ssm")

    def test_unknown_kind_rejected(self):
        # (c) 未知の種類は distill では InputError、_make_student では ValueError で拒否する
        with self.assertRaises(trainer.InputError):
            self._run("mamba2")
        with self.assertRaises(ValueError):
            distill._make_student({"arch": "mamba2", "d_model": 8, "n_layer": 1, "n_head": 2,
                                   "context": 8, "vocab_merges": 0})


if __name__ == "__main__":
    unittest.main()
