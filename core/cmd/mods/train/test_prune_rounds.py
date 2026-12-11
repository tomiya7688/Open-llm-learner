#!/usr/bin/env python3
# 剪定→回復の複数ラウンド（U527）の試験。ラウンドの記録、0 の割合の単調増加、入力の拒否、正本の不変を確かめる。
# {"責務":{"PruneRoundsTest":"ラウンドごとの記録・割合の増加・rounds.json・入力の拒否・正本の不変を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","2 ラウンド回して記録を見る","不正な ratios・sparse を拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class PruneRoundsTest(unittest.TestCase):
    # {"責務":{"PruneRoundsTest":"複数ラウンドの試験"},"引数":[],"戻り値":[]}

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

    def _req(self, **kw):
        # {"責務":{"_req":"既定の入力に上書きを足して返す"},"引数":{"kw":"上書き"},"戻り値":{"req":"入力"}}
        return {"model_dir": str(self.src), "out_dir": str(self.root / "out"), "dataset": str(self.data),
                "ratios": [0.2, 0.5], "recover_steps": 3, **kw}

    def test_two_rounds_record(self):
        # 2 ラウンドで割合が増え、記録が rounds.json に残り、正本は変わらない
        before = hashlib.sha256((self.src / "model.pt").read_bytes()).hexdigest()
        res = prune.prune_rounds(self._req())
        self.assertEqual([r["round"] for r in res["rounds"]], [1, 2])
        self.assertLess(res["rounds"][0]["zero_fraction"], res["rounds"][1]["zero_fraction"])
        for r in res["rounds"]:
            self.assertEqual(r["recover_steps"], 3)
            self.assertIn("loss_before", r)
            self.assertIn("loss_after", r)
        saved = json.loads((self.root / "out" / "rounds.json").read_text(encoding="utf-8"))
        self.assertEqual(len(saved["rounds"]), 2)
        self.assertEqual(res["final_dir"], str(self.root / "out" / "round-2"))
        self.assertEqual(before, hashlib.sha256((self.src / "model.pt").read_bytes()).hexdigest())

    def test_zero_steps_keeps_losses(self):
        # recover_steps 0 では各ラウンドの前後の損失が同じ
        res = prune.prune_rounds(self._req(recover_steps=0, ratios=[0.3]))
        self.assertEqual(res["rounds"][0]["loss_before"], res["rounds"][0]["loss_after"])

    def test_rejects_bad_input(self):
        # 空・減少・範囲外・sparse・出力先が正本と同じ入力を拒否する
        for kw in ({"ratios": []}, {"ratios": [0.5, 0.2]}, {"ratios": [1.5]}, {"ratios": [True]},
                   {"ratios": "0.3"}, {"sparse": True}, {"out_dir": str(self.src)}, {"dataset": ""}):
            with self.assertRaises(ValueError, msg=str(kw)):
                prune.prune_rounds(self._req(**kw))


if __name__ == "__main__":
    unittest.main()
