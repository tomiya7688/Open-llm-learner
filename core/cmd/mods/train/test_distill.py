#!/usr/bin/env python3
# 蒸留（U262b）の試験。生徒の損失が学習で下がること、生徒の成果物が読めること、不正な入力を拒否することを確かめる。
# {"責務":{"DistillTest":"蒸留で生徒の損失が下がり、成果物が読めて、範囲外の入力が拒否されることを確かめる"},
#  "処理":["小さな教師を学習する","生徒を蒸留する","生徒の損失の低下と成果物の読込みを見る","範囲外の入力を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 40}


class DistillTest(unittest.TestCase):
    # {"責務":{"DistillTest":"蒸留の試験"},"処理":["一時フォルダに教師と学習データを作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに教師の成果物とデータを作る"},"処理":["データを書く","教師を学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.teacher = self.root / "teacher"
        trainer.train({**TEACHER, "dataset": str(self.data), "out_dir": str(self.teacher)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _req(self, **over):
        # {"責務":{"_req":"蒸留の基本の入力を作る"},"引数":{"over":"上書きする項目"},"戻り値":{"req":"入力"}}
        base = {"teacher_dir": str(self.teacher), "out_dir": str(self.root / "student"), "dataset": str(self.data),
                "arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16,
                "steps": 60, "lr": 0.01, "seed": 0, "device": "cpu"}
        base.update(over)
        return base

    def test_student_loss_goes_down_and_artifact_loads(self):
        # 学習で生徒の損失が下がり、成果物が読み込め、出力が有限になる
        res = distill.distill(self._req())
        self.assertLess(res["student_loss"], res["student_loss_before"])
        model, cfg, _ = trainer.load_model(str(self.root / "student"), "cpu")
        self.assertEqual(cfg["arch"], "transformer")
        logits = model(__import__("torch").tensor([[1, 2, 3]]))
        self.assertTrue(__import__("torch").isfinite(logits).all())

    def test_refuses_bad_inputs(self):
        # 範囲外の温度・混合・反復数・生徒の構造・同じ出力先は拒否する
        bad = [{"temperature": 0}, {"temperature": 11}, {"alpha": 1.5}, {"steps": 0}, {"steps": 501},
               {"arch": "unknown"}, {"context": 99}]
        for over in bad:
            with self.subTest(over=over), self.assertRaises(trainer.InputError):
                distill.distill(self._req(**over))
        with self.assertRaises(trainer.InputError):
            distill.distill(self._req(out_dir=str(self.teacher)))


if __name__ == "__main__":
    unittest.main()
