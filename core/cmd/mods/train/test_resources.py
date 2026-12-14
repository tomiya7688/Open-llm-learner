# 学習の資源の設定（U400）の試験。スレッド数・優先度・一時停止の印・設定の検査・一時停止と再開を確かめる。
# {"責務":{"module":"resources.apply_limits・pause_requested・check_ram_limit と、trainer の pause_file・nice の検査と一時停止"}}
import os
import tempfile
import unittest
from unittest import mock

import resources
import trainer

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
        "steps": 4, "batch_size": 4, "log_every": 2, "device": "cpu"}


class ResourcesTest(unittest.TestCase):
    # {"責務":{"test_threads_zero_does_nothing":"threads 0 と nice 0 では何も適用しない"}}
    def test_threads_zero_does_nothing(self):
        with mock.patch("os.nice") as nice:
            r = resources.apply_limits({"threads": 0, "nice": 0})
        nice.assert_not_called()
        self.assertEqual(r["threads_applied"], 0)
        self.assertEqual(r["warnings"], [])

    # {"責務":{"test_nice_failure_is_recorded":"nice の失敗は例外にせず警告に残す"}}
    def test_nice_failure_is_recorded(self):
        with mock.patch("os.nice", side_effect=PermissionError("denied")):
            r = resources.apply_limits({"threads": 0, "nice": 5})
        self.assertEqual(r["nice_applied"], 0)
        self.assertEqual(len(r["warnings"]), 1)
        self.assertIn("nice", r["warnings"][0])

    # {"責務":{"test_pause_requested_follows_file":"pause_requested が印の有無で True と False を返す"}}
    def test_pause_requested_follows_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            mark = os.path.join(tmp, "pause")
            self.assertFalse(resources.pause_requested(mark))
            self.assertFalse(resources.pause_requested(""))
            open(mark, "w").close()
            self.assertTrue(resources.pause_requested(mark))

    # {"責務":{"test_ram_limit_rejects_when_too_small":"RAM の上限が見積もりより小さいと拒否する"}}
    def test_ram_limit_rejects_when_too_small(self):
        cfg = dict(trainer.DEFAULTS, ram_limit_mb=1)
        ok, reason = resources.check_ram_limit(cfg, {"ram_bytes": 2**40, "vram_bytes": 0})
        self.assertFalse(ok)
        self.assertIn("ram_limit_mb", reason)
        self.assertTrue(resources.check_ram_limit(dict(cfg, ram_limit_mb=0), {})[0])

    # {"責務":{"test_settings_reject_bad_types":"pause_file の型違いと nice の範囲外を拒否する"}}
    def test_settings_reject_bad_types(self):
        for bad in ({"pause_file": 5}, {"nice": -1}, {"nice": 20}, {"nice": "1"}, {"ram_limit_mb": -1}):
            with self.assertRaises(Exception, msg=str(bad)):
                trainer.settings(dict(BASE, **bad))
        self.assertEqual(trainer.settings(BASE)["pause_file"], resources.default_pause_file())

    # {"責務":{"test_pause_then_resume":"印があると保存して paused で戻り、印を消して resume すると完走する"}}
    def test_pause_then_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabd\n" * 60)
            mark = os.path.join(tmp, "pause")
            open(mark, "w").close()
            req = dict(BASE, dataset=data, out_dir=os.path.join(tmp, "out"), pause_file=mark)
            r = trainer.OPS["train"](req)
            self.assertTrue(r["paused"])
            self.assertEqual(r["paused_step"], 1)
            self.assertTrue(os.path.exists(os.path.join(tmp, "out", "checkpoint.pt")))
            os.remove(mark)
            r2 = trainer.OPS["train"](dict(req, resume=True))
            self.assertFalse(r2["paused"])
            self.assertTrue(os.path.exists(os.path.join(tmp, "out", "model.pt")))


if __name__ == "__main__":
    unittest.main()
