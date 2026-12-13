#!/usr/bin/env python3
# 時間枠を学習ループに接続した試験（U930）。枠の外で保存して止め、次の枠で resume から続けられることを確かめる。
# {"責務":{"WindowLoopTest":"time_window が無い時は従来どおり、枠の外では checkpoint を保存して paused_by_window で止まり、resume で続きから進むことを確かめる"},
#  "処理":["trainer.read_window_clock を差し替えて、枠の中と外を固定する","trainer.emit を差し替えて、出力の事象を集める","小さな学習（数ステップ）を回す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く（終わりに消す）"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "log_every": 1,
        "steps": 6, "checkpoint_every": 2}
WINDOW = {"start": "22:00", "end": "07:00"}  # 夜の枠（日をまたぐ）
INSIDE = (23 * 60, 0)  # 23:00（月曜）は枠の中
OUTSIDE = (12 * 60, 0)  # 12:00（月曜）は枠の外


class WindowLoopTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに入力を作り、時刻と出力の事象を差し替える"},
    #  "処理":["data.txt を書く","read_window_clock を self._clock に差し替える","emit を事象の記録に差し替える"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに data.txt を書く"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        with open(os.path.join(self.root, "data.txt"), "w", encoding="utf-8") as f:
            f.write("abcabcabc hello world " * 40)
        self.events = []
        self.clock = INSIDE
        self.clock_calls = 0
        self._orig_clock = trainer.read_window_clock
        self._orig_emit = trainer.emit
        trainer.read_window_clock = self._clock
        trainer.emit = lambda name, data: self.events.append((name, data))

    # {"責務":{"tearDown":"差し替えを元に戻し、一時フォルダを消す"},"処理":["read_window_clock と emit を戻す","一時フォルダを消す"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        trainer.read_window_clock = self._orig_clock
        trainer.emit = self._orig_emit
        self._tmp.cleanup()

    # {"責務":{"_clock":"差し替えた時刻を返し、呼ばれた回数を数える"},"戻り値":{"clock":"（0 時からの分, 曜日）"}}
    def _clock(self):
        self.clock_calls += 1
        return self.clock

    # {"責務":{"_req":"試験用の学習の要求を作る"},"処理":["BASE に入力と out_dir を重ねる","extra の項目を重ねる"],
    #  "引数":{"extra":"追加する要求の項目"},"戻り値":{"req":"学習の要求の辞書"}}
    def _req(self, out="out", **extra):
        return dict(BASE, dataset=os.path.join(self.root, "data.txt"), out_dir=os.path.join(self.root, out), **extra)

    # {"責務":{"test_without_time_window_is_unchanged":"time_window が無い学習は時刻を読まず、止まらず、同じ設定なら同じ結果になることを確かめる"},
    #  "処理":["枠の外の時刻にしても時刻を読まないことを確かめる","最後まで動き、paused_by_window が無いことを確かめる","同じ設定で二度回し、検証の損失が一致することを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"従来と違う時"}}
    def test_without_time_window_is_unchanged(self):
        self.clock = OUTSIDE
        result = trainer.train(self._req())
        self.assertEqual(self.clock_calls, 0)
        self.assertNotIn("paused_by_window", result)
        self.assertFalse(result.get("paused", False))
        self.assertEqual(result["steps"], 6)
        self.assertFalse(any(name == "paused_by_window" for name, _ in self.events))
        again = trainer.train(self._req(out="out2"))
        self.assertEqual(result["valid_loss"], again["valid_loss"])

    # {"責務":{"test_outside_window_saves_and_pauses":"枠の外の境界で checkpoint を保存し、paused_by_window を真にして止まることを確かめる"},
    #  "処理":["枠の外の時刻で学習する","paused_by_window・paused が真で、失敗ではないことを確かめる","checkpoint が保存されたことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"保存・印の扱いが違う時"}}
    def test_outside_window_saves_and_pauses(self):
        self.clock = OUTSIDE
        result = trainer.train(self._req(time_window=WINDOW))
        self.assertTrue(result["paused_by_window"])
        self.assertTrue(result["paused"])
        self.assertFalse(result.get("stopped", False))
        self.assertEqual(result["paused_step"], 2)  # checkpoint_every の最初の境界
        self.assertTrue(os.path.isfile(result["checkpoint"]))
        self.assertIn("paused_by_window", [name for name, _ in self.events])

    # {"責務":{"test_resume_continues_from_checkpoint":"枠の外で止めた checkpoint から、次の枠で resume すると続きから進むことを確かめる"},
    #  "処理":["枠の外で止める","枠の中の時刻で resume する","resume の開始位置が止めた step で、進捗が最後まで進むことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"続きから進まない時"}}
    def test_resume_continues_from_checkpoint(self):
        self.clock = OUTSIDE
        paused = trainer.train(self._req(time_window=WINDOW))
        self.events.clear()
        self.clock = INSIDE
        result = trainer.train(self._req(time_window=WINDOW, resume=True))
        resumes = [d for name, d in self.events if name == "resume"]
        self.assertEqual(resumes[0]["from_step"], paused["paused_step"])
        steps = [d["step"] for name, d in self.events if name == "progress"]
        self.assertGreater(max(steps), paused["paused_step"])
        self.assertEqual(max(steps), 6)
        self.assertFalse(result.get("paused_by_window", False))
        self.assertEqual(result["steps"], 6)

    # {"責務":{"test_bad_time_window_is_input_error":"形式の誤りや checkpoint_every の不足は、学習の開始前に入力の誤りとして止めることを確かめる"},
    #  "処理":["HH:MM の誤りを渡して InputError を確かめる","checkpoint_every が 0 の時の InputError を確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"入力の誤りを検出しない時"}}
    def test_bad_time_window_is_input_error(self):
        with self.assertRaises(trainer.InputError):
            trainer.train(self._req(time_window={"start": "25:00", "end": "07:00"}))
        with self.assertRaises(trainer.InputError):
            trainer.train(self._req(time_window=WINDOW, checkpoint_every=0))


if __name__ == "__main__":
    unittest.main()
