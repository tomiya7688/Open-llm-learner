#!/usr/bin/env python3
# 学習の時間帯（run_window・W42）の試験。N-gram（ngram_train）と gru（train）の両方で、時間帯の外では学習が止まり、保存先と理由が出ることを偽の時計で確かめる。
# {"責務":{"WindowNgramGruTest":"N-gram と gru の時間帯の判定・停止・保存先と理由の出力を偽の時計で確かめる"},
#  "処理":["時間帯の外（12 時）では N-gram の成果物（ngram.json）を書かずに止まり、保存先と理由を返す","時間帯の内（23 時）では N-gram の成果物を書いて完了する","gru は時間帯の外で step 0 の前に止まり、途中保存だけが残る","gru の時間帯の内では止まらず、最後まで学習する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "gru", "d_model": 16, "n_layer": 1, "context": 8, "batch_size": 4, "lr": 0.01,
        "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1, "steps": 6}
WINDOW = {"start": 22, "end": 6}  # 日をまたぐ夜の時間帯（23 時は内、12 時は外）


class WindowNgramGruTest(unittest.TestCase):
    # {"責務":{"WindowNgramGruTest":"N-gram と gru の時間帯の試験"},"処理":["各試験を個別に行う"],"引数":[],"戻り値":[],"副作用":{}}

    def _corpus(self, root):
        # 試験用の小さなコーパスを一時フォルダに書き、そのパスを返す
        path = os.path.join(root, "data.txt")
        Path(path).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        return path

    def _run_ngram_main(self, root, hour):
        # 標準入力の JSON で trainer.main（ngram_train）を動かし、RESULT 行の辞書を返す
        req = {"op": "ngram_train", "dataset": self._corpus(root), "out_dir": os.path.join(root, "ng"),
               "order": 3, "run_window": WINDOW}
        orig = trainer.read_gate_hour
        trainer.read_gate_hour = lambda: hour
        buf = io.StringIO()
        try:
            with mock.patch("sys.stdin", io.StringIO(json.dumps(req))), \
                    mock.patch("sys.argv", ["trainer.py"]), redirect_stdout(buf):
                trainer.main()
        finally:
            trainer.read_gate_hour = orig
        line = [ln for ln in buf.getvalue().splitlines() if ln.startswith("RESULT: ")]
        self.assertEqual(len(line), 1)
        return json.loads(line[0][len("RESULT: "):])

    def test_ngram_outside_window_pauses_and_reports_dir_and_reason(self):
        # N-gram は時間帯の外（12 時）なら成果物を書かず、保存先と理由を返して止まる
        with tempfile.TemporaryDirectory() as root:
            res = self._run_ngram_main(root, hour=12)
            self.assertTrue(res["paused_by_gate"])
            self.assertEqual(res["reason"], "outside_window")
            self.assertEqual(res["out_dir"], os.path.join(root, "ng"))
            self.assertFalse(os.path.exists(os.path.join(root, "ng", "ngram.json")))

    def test_ngram_inside_window_runs_to_completion(self):
        # N-gram は時間帯の内（23 時）なら従来どおり ngram.json を書いて完了する
        with tempfile.TemporaryDirectory() as root:
            res = self._run_ngram_main(root, hour=23)
            self.assertNotIn("paused_by_gate", res)
            self.assertTrue(os.path.exists(os.path.join(root, "ng", "ngram.json")))

    def test_gru_outside_window_pauses_before_first_step(self):
        # gru は時間帯の外（12 時）なら step 0 の前で止まり、途中保存（checkpoint）だけが残る
        with tempfile.TemporaryDirectory() as root:
            out = os.path.join(root, "o")
            orig = trainer.read_gate_hour
            trainer.read_gate_hour = lambda: 12
            try:
                res = trainer.train(dict(BASE, dataset=self._corpus(root), out_dir=out, run_window=WINDOW))
            finally:
                trainer.read_gate_hour = orig
            self.assertTrue(res["paused_by_gate"])
            self.assertEqual(res["paused_step"], 0)
            self.assertEqual(res["reason"], "outside_window")
            self.assertEqual(res["out_dir"], out)
            self.assertTrue(os.path.exists(res["checkpoint"]))
            self.assertFalse(os.path.exists(os.path.join(out, "model.pt")))

    def test_gru_inside_window_runs_to_end(self):
        # gru は時間帯の内（23 時）なら止まらず、最後まで学習して成果物を書く
        with tempfile.TemporaryDirectory() as root:
            out = os.path.join(root, "o")
            orig = trainer.read_gate_hour
            trainer.read_gate_hour = lambda: 23
            try:
                res = trainer.train(dict(BASE, dataset=self._corpus(root), out_dir=out, run_window=WINDOW))
            finally:
                trainer.read_gate_hour = orig
            self.assertNotIn("paused_by_gate", res)
            self.assertTrue(os.path.exists(os.path.join(out, "model.pt")))


if __name__ == "__main__":
    unittest.main()
