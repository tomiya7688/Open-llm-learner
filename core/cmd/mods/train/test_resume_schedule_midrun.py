#!/usr/bin/env python3
# 学習率の規則ごとに、途中保存（checkpoint.pt）が残る設定で走らせ、そこから実際に再開する経路の試験（U725）。再開の経路が通ったことも確かめる。
# {"責務":{"ResumeScheduleMidrunTest":"warmup_cosine と constant の両方で、途中保存から再開した結果が、同じ設定の通しの結果と一致すること"},
#  "処理":["同じ設定で 8 反復を 4 反復ごとの保存で走らせ、step 4 の checkpoint.pt が残ることを確かめる","resume=True で再開し、再開の経路を通った（最初から学習する旨の出力が無い）ことを確かめる","再開の結果の steps と valid_loss が、通しの結果と一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "lr": 0.01, "steps": 8, "lr_schedule": "warmup_cosine",
        "warmup_steps": 2}


class ResumeScheduleMidrunTest(unittest.TestCase):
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

    def _cut(self, out, **extra):
        # {"責務":{"_cut":"4 反復ごとに保存する設定で 8 反復を走らせ、途中保存の checkpoint.pt（step 4）が残ることを確かめる"},
        #  "引数":{"out":"出力先","extra":"追加の設定"},"戻り値":{"step":"checkpoint.pt に入っている反復"},
        #  "副作用":{"ファイル":"out の下に checkpoint.pt を書く"}}
        self._run(out, checkpoint_every=4, **extra)
        ckpt = self.root / out / "checkpoint.pt"
        self.assertTrue(ckpt.exists())  # 途中保存が残っていること（再開の前提）
        step = torch.load(ckpt, map_location="cpu", weights_only=True)["step"]
        self.assertEqual(step, 4)
        return step

    def _resume(self, out, **extra):
        # {"責務":{"_resume":"途中保存から resume=True で再開し、最初から学習していないことを出力で確かめる"},
        #  "引数":{"out":"出力先","extra":"追加の設定"},"戻り値":{"result":"再開した学習の結果"}}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = self._run(out, checkpoint_every=4, resume=True, **extra)
        self.assertNotIn("最初から学習します", buf.getvalue())  # 途中保存の経路を通ったこと
        return result

    def test_warmup_cosine_midrun_resume_matches_full_run(self):
        # {"責務":{"test_warmup_cosine_midrun_resume_matches_full_run":"warmup_cosine で途中保存（step 4）から再開した結果が、同じ設定の通しの結果と一致する"}}
        full = self._run("full", checkpoint_every=4)
        self._cut("cut")
        resumed = self._resume("cut")
        self.assertEqual(resumed["steps"], full["steps"])
        self.assertAlmostEqual(resumed["valid_loss"], full["valid_loss"], places=5)

    def test_constant_midrun_resume_matches_full_run(self):
        # {"責務":{"test_constant_midrun_resume_matches_full_run":"constant で途中保存（step 4）から再開した結果が、同じ設定の通しの結果と一致する"}}
        extra = {"lr_schedule": "constant", "warmup_steps": 0}
        full = self._run("full", checkpoint_every=4, **extra)
        self._cut("cut", **extra)
        resumed = self._resume("cut", **extra)
        self.assertEqual(resumed["steps"], full["steps"])
        self.assertAlmostEqual(resumed["valid_loss"], full["valid_loss"], places=5)


if __name__ == "__main__":
    unittest.main()
