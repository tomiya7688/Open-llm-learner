#!/usr/bin/env python3
# 余った資源の計算（U514）の試験。
# {"責務":{"module":"compute_spare と apply_spare_to_cfg の値・待機・既定不変を確かめる"},"引数":[],"戻り値":[],"副作用":"なし"}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resources  # noqa: E402

MIB = 2**20


class SpareTest(unittest.TestCase):
    # {"責務":{"SpareTest":"余った資源の計算を確かめる"},"引数":[],"戻り値":[]}

    def test_basic(self):
        s = resources.compute_spare(8, 2, 1000 * MIB)
        self.assertEqual((s["threads"], s["ram_limit_mb"], s["waiting"]), (4, 800, False))

    def test_min_one_thread(self):
        s = resources.compute_spare(4, 3.5, 100 * MIB)
        self.assertEqual(s["threads"], 1)
        self.assertFalse(s["waiting"])

    def test_no_free_core_waits(self):
        s = resources.compute_spare(4, 4, 100 * MIB)
        self.assertTrue(s["waiting"])
        self.assertIn("空きコア", s["reason"])

    def test_ram_below_min_waits(self):
        s = resources.compute_spare(4, 0, 100 * MIB, min_ram_mb=500)
        self.assertTrue(s["waiting"])
        self.assertIn("min_ram_mb", s["reason"])

    def test_unknown_values_change_nothing(self):
        s = resources.compute_spare(0, 0, 0)
        self.assertEqual((s["threads"], s["ram_limit_mb"], s["waiting"]), (0, 0, False))
        cfg = {"threads": 3, "ram_limit_mb": 50}
        self.assertEqual(resources.apply_spare_to_cfg(cfg, s), cfg)

    def test_bad_ratio(self):
        for bad in (0, 1.5, True, "x"):
            with self.assertRaises(ValueError):
                resources.compute_spare(4, 0, MIB, cpu_ratio=bad)
        with self.assertRaises(ValueError):
            resources.compute_spare(4, 0, MIB, ram_ratio=0)

    def test_apply_does_not_exceed_user_limit(self):
        s = resources.compute_spare(8, 0, 1000 * MIB)
        cfg = {"threads": 2, "ram_limit_mb": 0, "other": 1}
        new = resources.apply_spare_to_cfg(cfg, s)
        self.assertEqual((new["threads"], new["ram_limit_mb"], new["other"]), (2, 800, 1))
        self.assertEqual(cfg["threads"], 2)  # 元は変わらない

    def test_waiting_keeps_cfg(self):
        cfg = {"threads": 5}
        s = resources.compute_spare(4, 4, 0)
        self.assertEqual(resources.apply_spare_to_cfg(cfg, s), cfg)

    def test_feeds_check_ram_limit(self):
        cfg = resources.apply_spare_to_cfg({}, resources.compute_spare(4, 0, 64 * MIB))
        self.assertEqual(cfg["ram_limit_mb"], 51)
        ok, reason = resources.check_ram_limit(
            dict(cfg, d_model=64, n_layer=2, n_head=2, vocab_size=300, block_size=64, batch_size=4),
            {"ram_bytes": 10**10, "vram_bytes": 0})
        self.assertIsInstance(ok, bool)


if __name__ == "__main__":
    unittest.main()
