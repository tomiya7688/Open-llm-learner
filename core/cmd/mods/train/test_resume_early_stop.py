#!/usr/bin/env python3
# 再開と早期終了の組み合わせ（U298）の試験。途中で保存した学習を再開しても、早期終了の判断と最良の重みが一度に走らせた場合と一致することを確かめる。
# {"責務":{"ResumeEarlyStopTest":"チェックポイントからの再開で、早期終了の結果が一度に走らせた場合と一致することを確かめる"},
#  "処理":["早期終了の設定で一度に学習する","同じ設定で途中のチェックポイントから再開する","止まった段階と最良の段階が一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu", "lr": 0.5, "steps": 200, "patience": 1, "eval_every": 2}


class ResumeEarlyStopTest(unittest.TestCase):
    # {"責務":{"ResumeEarlyStopTest":"再開と早期終了の一致を確かめる"},"処理":["一時フォルダとデータを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_resume_gives_same_early_stop_as_fresh_run(self):
        # 途中（checkpoint_every）で保存して中断した実行を再開すると、一度に走らせた結果と止まった段階・最良の段階が一致する
        fresh = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "fresh")})
        self.assertTrue(fresh["stopped_early"])
        part_dir = self.root / "part"
        # 同じ設定で 5 反復だけ走らせ、4 反復のチェックポイント（早期終了の状態を含む）を残す
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(part_dir), "checkpoint_every": 4,
                       "steps": 5})
        resumed = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(part_dir),
                                 "checkpoint_every": 4, "resume": True})
        self.assertEqual(resumed["stopped_step"], fresh["stopped_step"])
        self.assertEqual(resumed["best_step"], fresh["best_step"])
        self.assertAlmostEqual(resumed["valid_loss"], fresh["valid_loss"], places=5)


if __name__ == "__main__":
    unittest.main()
