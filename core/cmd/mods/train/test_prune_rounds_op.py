#!/usr/bin/env python3
# prune_rounds の op 表への登録（U546）の試験。
# {"責務":{"PruneRoundsOpTest":"trainer の OPS に prune_rounds が登録され、入口から呼べ、不正な入力を拒否することを確かめる"},
#  "処理":["OPS に登録されていることを見る","小さな成果物で OPS 経由に 1 ラウンド回す","空の要求と不正な ratios を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class PruneRoundsOpTest(unittest.TestCase):
    # {"責務":{"PruneRoundsOpTest":"op 表の prune_rounds を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"データと正本の成果物を作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.src)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_registered(self):
        # OPS に prune_rounds があり、既存の prune も残る
        self.assertIn("prune_rounds", trainer.OPS)
        self.assertIn("prune", trainer.OPS)

    def test_run_through_ops(self):
        # OPS 経由で 1 ラウンド回り、記録と最後の派生が返る
        res = trainer.OPS["prune_rounds"]({"op": "prune_rounds", "model_dir": str(self.src),
                                           "out_dir": str(self.root / "out"), "dataset": str(self.data),
                                           "ratios": [0.3], "recover_steps": 2})
        self.assertEqual(len(res["rounds"]), 1)
        self.assertEqual(res["final_dir"], str(self.root / "out" / "round-1"))

    def test_empty_request_rejected(self):
        # 空の要求は成功せずに ValueError で止まる
        with self.assertRaises(ValueError):
            trainer.OPS["prune_rounds"]({})

    def test_bad_ratios_rejected(self):
        # 減少する割合の列は拒否する
        with self.assertRaises(ValueError):
            trainer.OPS["prune_rounds"]({"model_dir": str(self.src), "out_dir": str(self.root / "o2"),
                                         "dataset": str(self.data), "ratios": [0.5, 0.2]})


if __name__ == "__main__":
    unittest.main()
