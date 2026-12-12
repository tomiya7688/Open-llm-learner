#!/usr/bin/env python3
# 余力判定を走行中の学習へ接続した試験（U661）。
# {"責務":{"HeadroomTrainingTest":"余力判定が停止を返したら学習が止まり、無効なら従来どおり最後まで動くことを確かめる"},
#  "処理":["trainer.read_headroom_decision を差し替えて判定を固定する","小さな学習を数秒で回す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1, "steps": 6}


class HeadroomTrainingTest(unittest.TestCase):
    # {"責務":{"_run"},"処理":["判定を差し替えて学習し、判定の呼び出し回数を数える"],
    #  "引数":{"root":"フォルダ","decision":"返す判定","extra":"追加の要求"},"戻り値":"（結果, 判定の呼び出し回数）"}
    def _run(self, root, decision, **extra):
        with open(os.path.join(root, "data.txt"), "w", encoding="utf-8") as f:
            f.write("abcabcabc hello world " * 40)
        calls = []
        orig = trainer.read_headroom_decision
        trainer.read_headroom_decision = lambda cfg: (calls.append(1), decision)[1]
        try:
            req = dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=os.path.join(root, "out"), **extra)
            return trainer.train(req), len(calls)
        finally:
            trainer.read_headroom_decision = orig

    def test_stop_decision_stops_training(self):
        # 開始時は run、2 反復ごとの判定が stop を返したら、その反復で止まる
        seq = iter([{"action": "run", "threads": 1, "parallel": 1, "reason": None}])
        stop = {"action": "stop", "threads": 0, "parallel": 0, "reason": "outside_window"}
        with tempfile.TemporaryDirectory() as root:
            orig = trainer.read_headroom_decision
            with open(os.path.join(root, "data.txt"), "w", encoding="utf-8") as f:
                f.write("abcabcabc hello world " * 40)
            trainer.read_headroom_decision = lambda cfg: next(seq, stop)
            try:
                req = dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=os.path.join(root, "out"),
                           headroom_enabled=True, headroom_every=2)
                result = trainer.train(req)
            finally:
                trainer.read_headroom_decision = orig
            self.assertTrue(result.get("stopped"))
            self.assertEqual(result["stopped_at_step"], 2)
            self.assertTrue(os.path.isfile(result["checkpoint"]))

    def test_disabled_runs_to_end(self):
        # 無効（既定）なら判定は呼ばれず、最後まで動く
        stop = {"action": "stop", "threads": 0, "parallel": 0, "reason": "outside_window"}
        with tempfile.TemporaryDirectory() as root:
            result, calls = self._run(root, stop)
            self.assertEqual(calls, 0)
            self.assertFalse(result.get("stopped"))
            self.assertEqual(result["steps"], 6)
            self.assertTrue(os.path.isfile(os.path.join(root, "out", "model.pt")))

    def test_throttle_keeps_running(self):
        # throttle は止めず、最後まで動く
        thr = {"action": "throttle", "threads": 1, "parallel": 1, "reason": "low_headroom"}
        with tempfile.TemporaryDirectory() as root:
            result, calls = self._run(root, thr, headroom_enabled=True, headroom_every=2)
            self.assertGreaterEqual(calls, 3)
            self.assertFalse(result.get("stopped"))


if __name__ == "__main__":
    unittest.main()
