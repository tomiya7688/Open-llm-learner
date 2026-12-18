#!/usr/bin/env python3
# 時間帯の判定の配線の試験（U3801）。偽の時計で pause・run の判定経路を確かめる。
# {"責務":{"ScheduleWiringTest":"trainer の gate_should_pause と、学習ループでの停止を偽の時計で確かめる"},
#  "処理":["時間帯なしは常に続行","時間帯の内は run（続行）、外は pause","不正な run_window は InputError","偽の時計で step 3 の前に停止し途中保存が残る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1}


class ScheduleWiringTest(unittest.TestCase):
    # {"責務":{"ScheduleWiringTest":"時間帯の配線の試験"},"処理":["各試験を個別に行う"],"引数":[],"戻り値":[],"副作用":{}}

    def test_no_window_never_pauses(self):
        for hour in (0, 12, 23):
            self.assertFalse(trainer.gate_should_pause({"run_window": None}, hour))
            self.assertFalse(trainer.gate_should_pause({}, hour))

    def test_inside_runs_outside_pauses(self):
        cfg = {"run_window": {"start": 22, "end": 6}}  # 日をまたぐ夜の時間帯
        self.assertFalse(trainer.gate_should_pause(cfg, 23))  # run（続行）
        self.assertFalse(trainer.gate_should_pause(cfg, 5))
        self.assertTrue(trainer.gate_should_pause(cfg, 6))  # 終了の時は含まない
        self.assertTrue(trainer.gate_should_pause(cfg, 12))

    def test_invalid_window_rejected(self):
        for bad in ({"start": 1}, {"start": 1, "end": 24}, {"start": 3, "end": 3}, {"start": True, "end": 5}, "x"):
            with self.assertRaises(trainer.InputError):
                trainer._check_gate_keys({"run_window": bad})

    def test_loop_pauses_with_fake_clock_and_saves_checkpoint(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            out = os.path.join(root, "o")
            calls = []

            def fake_clock():
                calls.append(1)
                return 23 if len(calls) <= 2 else 12  # 3 回目の判定（step 3 の前）で時間帯の外になる

            orig = trainer.read_gate_hour
            trainer.read_gate_hour = fake_clock
            try:
                res = trainer.train(dict(BASE, dataset=os.path.join(root, "data.txt"), out_dir=out, steps=6,
                                         run_window={"start": 22, "end": 6}))
            finally:
                trainer.read_gate_hour = orig
            self.assertTrue(res["paused_by_gate"])
            self.assertEqual(res["paused_step"], 2)
            self.assertTrue(os.path.exists(res["checkpoint"]))
            self.assertFalse(os.path.exists(os.path.join(out, "model.pt")))

    def test_cli_stdin_entry_pauses_outside_window(self):
        # 標準入力の JSON で動く trainer.main（CLI の入口）から、時間帯の外で止まることを確かめる
        import io
        import json
        from contextlib import redirect_stdout
        from unittest import mock
        with tempfile.TemporaryDirectory() as root:
            Path(root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
            out = os.path.join(root, "o")
            req = dict(BASE, op="train", dataset=os.path.join(root, "data.txt"), out_dir=out, steps=6,
                       run_window={"start": 22, "end": 6})
            orig = trainer.read_gate_hour
            trainer.read_gate_hour = lambda: 12  # 時間帯の外（12 時）
            buf = io.StringIO()
            try:
                with mock.patch("sys.stdin", io.StringIO(json.dumps(req))), redirect_stdout(buf):
                    trainer.main()
            finally:
                trainer.read_gate_hour = orig
            line = [ln for ln in buf.getvalue().splitlines() if ln.startswith("RESULT: ")]
            self.assertEqual(len(line), 1)
            res = json.loads(line[0][len("RESULT: "):])
            self.assertTrue(res["paused_by_gate"])
            self.assertEqual(res["paused_step"], 0)
            self.assertFalse(os.path.exists(os.path.join(out, "model.pt")))


if __name__ == "__main__":
    unittest.main()
