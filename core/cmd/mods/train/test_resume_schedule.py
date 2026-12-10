#!/usr/bin/env python3
# 学習率の規則と途中再開の関係を確かめる試験（U301・U302）。減衰のある規則は同じ反復数の再開だけを許し、一定の規則は二回に分けた再開も一致させる。
# {"責務":{"ResumeScheduleTest":"warmup_cosine は同じ反復数の再開で一致し、反復数の変更を拒否すること。一定の規則は二回に分けた再開でも一致すること"},
#  "処理":["同じ設定で一度に走らせた結果を作り、4 反復のチェックポイントから再開する","減衰の途中で反復数を変えた再開が拒否されることを見る","学習率が一定の時、二回に分けて再開しても一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 8, "lr_schedule": "warmup_cosine",
        "warmup_steps": 2}


class ResumeScheduleTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダと学習用のテキストを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "train.txt"
        self.data.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _run(self, out, **extra):
        # {"責務":{"_run":"BASE に追加の設定を重ねて学習を一度走らせる"},"引数":{"out":"出力先","extra":"追加の設定"},"戻り値":{"result":"学習の結果"}}
        return trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / out), **extra})

    def test_warmup_cosine_resume_matches_fresh_run(self):
        # {"責務":{"test_warmup_cosine_resume_matches_fresh_run":"warmup_cosine の途中（4 反復）で中断した同じ設定の学習を再開すると、一度に走らせた結果と一致する"}}
        fresh = self._run("fresh", checkpoint_every=4)  # 4 反復のチェックポイントが残る
        resumed = self._run("fresh", checkpoint_every=4, resume=True)
        self.assertEqual(resumed["steps"], fresh["steps"])
        self.assertAlmostEqual(resumed["valid_loss"], fresh["valid_loss"], places=5)

    def test_warmup_cosine_refuses_a_resume_with_other_steps(self):
        # {"責務":{"test_warmup_cosine_refuses_a_resume_with_other_steps":"減衰の途中で、反復数を変えて再開すると拒否する"}}
        self._run("fresh", checkpoint_every=4)
        with self.assertRaises(trainer.InputError):
            self._run("fresh", checkpoint_every=4, resume=True, steps=6)

    def test_constant_two_resumes_match_fresh_run(self):
        # {"責務":{"test_constant_two_resumes_match_fresh_run":"学習率が一定の時、3 反復→5 反復→8 反復と二回再開しても、一度に走らせた結果と一致する"}}
        fresh = self._run("fresh", lr_schedule="constant", warmup_steps=0)
        self._run("cut", lr_schedule="constant", warmup_steps=0, checkpoint_every=2, steps=3)
        self._run("cut", lr_schedule="constant", warmup_steps=0, checkpoint_every=2, steps=5, resume=True)
        resumed = self._run("cut", lr_schedule="constant", warmup_steps=0, checkpoint_every=2, resume=True)
        self.assertAlmostEqual(resumed["valid_loss"], fresh["valid_loss"], places=5)

if __name__ == "__main__":
    unittest.main()
