#!/usr/bin/env python3
# 学習の一時停止と再開の CLI 操作（pause・resume）の試験（U1309）。既存の印（pause_file）の仕組みを使うことを確かめる。
# {"責務":{"module":"pause・resume の op が印を立てる・外すこと、停止の無い時の再開が失敗しないこと、停止点から再開できることを確かめる"},
#  "処理":["一時フォルダの印を使い、trainer.OPS の pause・resume を直接呼ぶ","停止後に学習し、再開して一度の学習と重みが一致するかを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけ（既定の印は XDG_STATE_HOME を一時フォルダへ向けて使う）"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resources  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw", "steps": 6,
        "checkpoint_every": 0}


# {"責務":{"CliPauseResumeTest":"pause・resume の印の操作と、停止点からの再開を確かめる"},
#  "処理":["各試験は一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
class CliPauseResumeTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと印のパスを用意し、既定の印の場所を一時フォルダへ向ける"}}
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.pf = os.path.join(self.root, "pause.flag")
        env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": os.path.join(self.root, "state")})
        env.start()
        self.addCleanup(env.stop)

    # {"責務":{"test_pause_creates_flag":"停止の要求で印のファイルが作られ、結果に paused が真で出る"}}
    def test_pause_creates_flag(self):
        res = trainer.OPS["pause"]({"op": "pause", "pause_file": self.pf})
        self.assertTrue(os.path.exists(self.pf))
        self.assertEqual(res["action"], "created")
        self.assertTrue(res["paused"])
        self.assertEqual(res["pause_file"], self.pf)

    # {"責務":{"test_resume_removes_flag":"再開の要求で印のファイルが消え、結果に paused が偽で出る"}}
    def test_resume_removes_flag(self):
        trainer.OPS["pause"]({"op": "pause", "pause_file": self.pf})
        res = trainer.OPS["resume"]({"op": "resume", "pause_file": self.pf})
        self.assertFalse(os.path.exists(self.pf))
        self.assertEqual(res["action"], "removed")
        self.assertFalse(res["paused"])

    # {"責務":{"test_resume_without_pause_is_noop":"停止の無い時の再開は失敗せず、何も作らず・消さない"}}
    def test_resume_without_pause_is_noop(self):
        res = trainer.OPS["resume"]({"op": "resume", "pause_file": self.pf})
        self.assertEqual(res["action"], "unchanged")
        self.assertFalse(res["paused"])
        self.assertFalse(os.path.exists(self.pf))

    # {"責務":{"test_many_toggles_stay_consistent":"停止と再開を何度繰り返しても、印の有無が要求と一致し続ける"}}
    def test_many_toggles_stay_consistent(self):
        for i in range(25):
            with self.subTest(i=i):
                p = trainer.OPS["pause"]({"op": "pause", "pause_file": self.pf})
                p2 = trainer.OPS["pause"]({"op": "pause", "pause_file": self.pf})  # 二度目の停止は何もしない
                self.assertTrue(os.path.exists(self.pf))
                self.assertEqual(p2["action"], "unchanged")
                self.assertTrue(p["paused"])
                r = trainer.OPS["resume"]({"op": "resume", "pause_file": self.pf})
                r2 = trainer.OPS["resume"]({"op": "resume", "pause_file": self.pf})  # 二度目の再開も失敗しない
                self.assertFalse(os.path.exists(self.pf))
                self.assertEqual(r2["action"], "unchanged")
                self.assertFalse(r["paused"])

    # {"責務":{"test_default_flag_is_training_default":"pause_file を省略すると学習の既定の印を使う"}}
    def test_default_flag_is_training_default(self):
        res = trainer.OPS["pause"]({"op": "pause"})
        self.assertEqual(res["pause_file"], resources.default_pause_file())
        self.assertTrue(os.path.exists(res["pause_file"]))
        trainer.OPS["resume"]({"op": "resume"})
        self.assertFalse(os.path.exists(res["pause_file"]))

    # {"責務":{"test_rejects_bad_request":"空の要求・空の pause_file・文字列でない pause_file は InputError"}}
    def test_rejects_bad_request(self):
        for op in ("pause", "resume"):
            for bad in ([], None, 3, {}):
                with self.subTest(op=op, bad=bad):
                    with self.assertRaises(trainer.InputError):
                        trainer.OPS[op](bad)
            for bad_path in ("", 5):
                with self.subTest(op=op, bad_path=bad_path):
                    with self.assertRaises(trainer.InputError):
                        trainer.OPS[op]({"op": op, "pause_file": bad_path})
        self.assertFalse(os.path.exists(self.pf))

    # {"責務":{"test_resume_continues_from_stop_point":"印で止めた学習を再開すると、一度の学習と同じ重みになる（停止点から続く）"}}
    def test_resume_continues_from_stop_point(self):
        Path(self.root, "data.txt").write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        data = os.path.join(self.root, "data.txt")

        fresh_out = os.path.join(self.root, "fresh")
        trainer.train(dict(BASE, dataset=data, out_dir=fresh_out))

        out = os.path.join(self.root, "paused")
        trainer.OPS["pause"]({"op": "pause", "pause_file": self.pf})
        stopped = trainer.train(dict(BASE, dataset=data, out_dir=out, pause_file=self.pf))
        self.assertTrue(stopped["paused"])
        self.assertLess(stopped["paused_step"], BASE["steps"])

        trainer.OPS["resume"]({"op": "resume", "pause_file": self.pf})
        done = trainer.train(dict(BASE, dataset=data, out_dir=out, pause_file=self.pf, resume=True))
        self.assertFalse(done.get("paused", False))

        import torch
        a = torch.load(os.path.join(fresh_out, "model.pt"), weights_only=True)
        b = torch.load(os.path.join(out, "model.pt"), weights_only=True)
        self.assertEqual(a.keys(), b.keys())
        for k in a:
            self.assertTrue(torch.allclose(a[k], b[k]), k)


if __name__ == "__main__":
    unittest.main()
