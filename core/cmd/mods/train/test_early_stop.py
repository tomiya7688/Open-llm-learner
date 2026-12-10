#!/usr/bin/env python3
# 学習の途中の早期終了（U293）の試験。改善が止まった時に止まり、最良の重みを残すことを確かめる。
# {"責務":{"EarlyStopTest":"早期終了の発火、最良の段階の記録、既定（0）で止まらないこと、不正な値の拒否を確かめる"},
#  "処理":["patience 0 では全反復を回すことを見る","学習率の大きすぎる設定で早期終了すること、最良の段階を記録することを見る","不正な patience を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class EarlyStopTest(unittest.TestCase):
    # {"責務":{"EarlyStopTest":"早期終了の挙動を確かめる"},"処理":["一時フォルダとデータを用意する"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_default_runs_all_steps(self):
        # patience 既定の 0 は早期終了せず、全反復を回す
        res = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "a"), "steps": 12})
        self.assertFalse(res.get("stopped_early", False))

    def test_stops_when_validation_stops_improving(self):
        # 検証を 2 反復ごとに測り、改善が 1 回続けて止まったら止める。最良の段階は記録される
        res = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "b"),
                             "steps": 200, "lr": 0.5, "patience": 1, "eval_every": 2})
        self.assertTrue(res["stopped_early"])
        self.assertLess(res["stopped_step"], 200)
        self.assertLessEqual(res["best_step"], res["stopped_step"])
        self.assertTrue(res["valid_loss"] == res["valid_loss"])  # 有限（NaN でない）

    def test_refuses_bad_values(self):
        # patience は 0 以上、eval_every は 1 以上の整数に限る
        for extra in [{"patience": -1}, {"patience": 1.5}, {"eval_every": 0}]:
            with self.subTest(extra=extra), self.assertRaises(trainer.InputError):
                trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "c"),
                               "steps": 4, **extra})


if __name__ == "__main__":
    unittest.main()
