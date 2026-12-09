#!/usr/bin/env python3
# 学習の再開を、専用の保存先（checkpoint_store）経由で行う試験。途中の checkpoint を保存先に置き、
# 別のフォルダに取り戻してから再開した結果が、一度の学習と同じ重みになることを確かめる（通信なし・ローカルの裸リポジトリ）。
# {"責務":{"ResumeStoreTest":"checkpoint の保存先への往復を挟んでも、再開の結果が一度の学習と一致することを確かめる"},
#  "処理":["一時フォルダに裸リポジトリとデータを作る","一度の学習の成果物を作る","途中の checkpoint を保存先に置く",
#    "別のフォルダに取り戻して再開し、一度の学習と重みを比べる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "tools" / "cloud"))
import trainer  # noqa: E402
import checkpoint_store as cs  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw"}


class ResumeStoreTest(unittest.TestCase):
    # {"責務":{"ResumeStoreTest":"保存先を挟んだ学習の再開"},"処理":["各試験は一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def _train(self, root, name, **extra):
        # {"責務":{"_train":"指定の設定で学習し、成果物のフォルダを返す"},"引数":{"root":"フォルダ","name":"成果物の名前","extra":"追加の設定"},"戻り値":"成果物のフォルダ"}
        out = os.path.join(root, name)
        trainer.train(dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=out, **extra))
        return out

    def test_resume_through_store_matches_fresh_run(self):
        # 途中（step 3）の checkpoint を保存先に置き、別のフォルダに取り戻して再開した重みは、一度の学習（step 6）と一致する
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            fresh = self._train(root, "fresh", steps=6, checkpoint_every=0)
            partial = self._train(root, "partial", steps=6, checkpoint_every=3)
            remote = Path(root, "remote.git")
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            url = remote.as_uri()
            cs.save(partial, url, "training-checkpoints-resume", os.path.join(root, "w-save"))
            # 保存先から、学習の作業フォルダとは別の場所へ取り戻す（別のセッションを模す）
            restored = os.path.join(root, "restored")
            cs.restore(restored, url, "training-checkpoints-resume", os.path.join(root, "w-restore"))
            resumed = self._train(root, "restored", steps=6, checkpoint_every=0, resume=True)
            self.assertTrue(os.path.exists(os.path.join(resumed, "model.pt")))
            a = torch.load(os.path.join(fresh, "model.pt"), weights_only=True)
            b = torch.load(os.path.join(resumed, "model.pt"), weights_only=True)
            self.assertEqual(a.keys(), b.keys())
            for k in a:
                self.assertTrue(torch.allclose(a[k].float(), b[k].float(), atol=1e-6), k)


if __name__ == "__main__":
    unittest.main()
