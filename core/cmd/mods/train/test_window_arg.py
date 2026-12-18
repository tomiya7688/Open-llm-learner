#!/usr/bin/env python3
# CLI の --window 引数の試験（W9）。引数で時間帯を渡すと、時間帯の外で学習が止まることを偽の時計で確かめる。
# {"責務":{"WindowArgTest":"--window 引数が run_window として学習の入口に届き、時間帯の外で止まることを確かめる"},
#  "処理":["--window 22-6 で時間帯の外（12 時）の時に paused_by_gate になる","形の誤った --window は失敗する"],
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

BASE = {"op": "train", "arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1, "steps": 6}


class WindowArgTest(unittest.TestCase):
    # {"責務":{"WindowArgTest":"--window 引数の試験"},"処理":["各試験を個別に行う"],"引数":[],"戻り値":[],"副作用":{}}

    def _run_main(self, root, argv, hour):
        # 標準入力の JSON と引数で trainer.main を動かし、標準出力を返す
        Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        req = dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=os.path.join(root, "o"))
        orig = trainer.read_gate_hour
        trainer.read_gate_hour = lambda: hour
        buf = io.StringIO()
        try:
            with mock.patch("sys.stdin", io.StringIO(json.dumps(req))), \
                    mock.patch("sys.argv", ["trainer.py"] + argv), redirect_stdout(buf):
                trainer.main()
        finally:
            trainer.read_gate_hour = orig
        return buf.getvalue()

    def test_window_arg_pauses_outside_window(self):
        # --window 22-6 を渡し、12 時（時間帯の外）なら、step 0 の前で止まり、途中保存だけが残る
        with tempfile.TemporaryDirectory() as root:
            out = self._run_main(root, ["--window", "22-6"], hour=12)
            line = [ln for ln in out.splitlines() if ln.startswith("RESULT: ")]
            self.assertEqual(len(line), 1)
            res = json.loads(line[0][len("RESULT: "):])
            self.assertTrue(res["paused_by_gate"])
            self.assertEqual(res["paused_step"], 0)
            self.assertFalse(os.path.exists(os.path.join(root, "o", "model.pt")))

    def test_bad_window_arg_fails(self):
        # 形の誤った --window（区切りが無い・引数が無い）は、学習を始めずに失敗する
        for argv in (["--window", "22"], ["--window"]):
            with tempfile.TemporaryDirectory() as root:
                with self.assertRaises(SystemExit):
                    self._run_main(root, argv, hour=12)


if __name__ == "__main__":
    unittest.main()
