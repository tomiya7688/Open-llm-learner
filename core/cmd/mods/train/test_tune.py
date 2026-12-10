#!/usr/bin/env python3
# 学習率の探索（U261）の試験。表の並び、最良の成果物、候補の拒否を確かめる。
# {"責務":{"TuneTest":"候補ごとに学習し、損失の小さい順の表と best を作り、不正な候補を拒否することを確かめる"},
#  "処理":["小さなデータで 3 候補の探索を行う","表の並び・最良の一致・best の読込みを見る","不正な候補を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402
import tune  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class TuneTest(unittest.TestCase):
    # {"責務":{"TuneTest":"学習率の探索の表・best・拒否を確かめる"},"処理":["一時フォルダにデータを作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータを作る"},"処理":["テキストを書く"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_table_is_sorted_and_best_is_the_minimum(self):
        # 表は検証の損失の小さい順で、best の学習率は先頭の候補と一致する
        out = self.root / "search"
        res = tune.lr_search({**BASE, "dataset": str(self.data), "out_dir": str(out),
                              "lrs": [0.001, 0.01, 0.1], "steps": 20})
        losses = [row["valid_loss"] for row in res["table"]]
        self.assertEqual(losses, sorted(losses))
        self.assertEqual(res["best_lr"], res["table"][0]["lr"])
        self.assertTrue(all(row["perplexity"] > 0 for row in res["table"]))
        model, cfg, _ = trainer.load_model(res["best_dir"], "cpu")
        self.assertEqual(cfg["arch"], "transformer")

    def test_refuses_bad_candidates(self):
        # 空・多すぎ・範囲外・重複・論理値は拒否する（反復数の誤りも拒否する）
        bad = [[], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], [0], [1.0], [-0.1], [0.1, 0.1], [True]]
        for lrs in bad:
            with self.subTest(lrs=lrs), self.assertRaises(trainer.InputError):
                tune.lr_search({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "x"), "lrs": lrs})
        with self.assertRaises(trainer.InputError):
            tune.lr_search({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "y"),
                            "lrs": [0.01], "steps": 0})

    def test_halving_stops_bad_candidates_early(self):
        # 段階を増やすと、後半の候補は打ち切られ、最終の段階まで残った候補だけが best になる
        out = self.root / "halve"
        res = tune.lr_search({**BASE, "dataset": str(self.data), "out_dir": str(out),
                              "lrs": [0.001, 0.01, 0.1, 0.2], "steps": 40, "rungs": 2})
        trained = {row["lr"]: row["steps_trained"] for row in res["table"]}
        stopped = [row for row in res["table"] if row["stopped_early"]]
        self.assertEqual(len(stopped), 2)
        self.assertTrue(all(row["steps_trained"] == 20 for row in stopped))
        self.assertTrue(all(row["steps_trained"] == 40 for row in res["table"] if not row["stopped_early"]))
        self.assertIn(res["best_lr"], [row["lr"] for row in res["table"] if not row["stopped_early"]])
        self.assertEqual(sorted(trained.values()), [20, 20, 40, 40])

    def test_refuses_bad_rungs(self):
        # 段階の数は 1 から 4 の整数に限る
        for rungs in [0, 5, True, 1.5]:
            with self.subTest(rungs=rungs), self.assertRaises(trainer.InputError):
                tune.lr_search({**BASE, "dataset": str(self.data), "out_dir": str(self.root / "r"),
                                "lrs": [0.01, 0.1], "steps": 8, "rungs": rungs})


if __name__ == "__main__":
    unittest.main()
