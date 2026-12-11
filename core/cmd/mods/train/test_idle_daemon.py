# アイドル監視の常駐（U515）の試験。周期の待ちは短くし、判定は偽の関数で行う。
import json
import threading
import unittest

import idle_daemon
import serve_main


class TestIdleDaemon(unittest.TestCase):
    def test_default_is_stopped(self):
        st = idle_daemon.status()
        self.assertFalse(st["running"])
        self.assertEqual(st["ticks"], 0)
        self.assertIsNone(st["last"])

    def test_interval_validation(self):
        for bad in (0, 0.5, True, "5", None):
            with self.assertRaises(ValueError):
                idle_daemon.IdleMonitor(interval=bad)

    def test_tick_records_result_without_starting(self):
        mon = idle_daemon.IdleMonitor(check=lambda req: {"run": True, "reason": "idle", "now": "12:00", "pause_action": "none"})
        mon.tick()
        st = mon.status()
        self.assertFalse(st["running"])
        self.assertEqual(st["ticks"], 1)
        self.assertEqual(st["last"], {"run": True, "reason": "idle", "now": "12:00"})

    def test_start_runs_periodically_stop_and_resume(self):
        hit = threading.Semaphore(0)

        def check(req):
            hit.release()
            return {"run": False, "reason": "user_active", "now": "00:00"}

        mon = idle_daemon.IdleMonitor(interval=1.0, check=check)
        mon.interval = 0.01  # 試験のため下限を回避して短くする
        self.assertTrue(mon.start())
        self.assertFalse(mon.start())  # 二重起動しない
        self.assertTrue(hit.acquire(timeout=3) and hit.acquire(timeout=3))  # 周期で複数回呼ばれる
        self.assertTrue(mon.status()["running"])
        self.assertTrue(mon.stop())
        self.assertFalse(mon.status()["running"])
        ticks = mon.status()["ticks"]
        self.assertFalse(mon.stop())  # 止まっていれば False
        self.assertTrue(mon.start())  # 再開
        self.assertTrue(hit.acquire(timeout=3))
        mon.stop()
        self.assertGreater(mon.status()["ticks"], ticks)

    def test_error_counts_and_sets_safe_pause(self):
        import os
        import tempfile

        def boom(req):
            raise RuntimeError("読めません")

        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "pause")
            mon = idle_daemon.IdleMonitor(req={"enabled": True, "pause_file": pf}, check=boom)
            self.assertIsNone(mon.tick())
            st = mon.status()
            self.assertEqual(st["errors"], 1)
            self.assertIn("RuntimeError", st["last_error"])
            self.assertTrue(os.path.exists(pf))  # 安全側（停止）
            self.assertNotIn(pf, json.dumps(st))

    def test_error_without_enabled_does_not_touch_pause(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "pause")
            mon = idle_daemon.IdleMonitor(req={"pause_file": pf}, check=lambda r: 1 / 0)
            mon.tick()
            self.assertFalse(os.path.exists(pf))

    def test_resources_doc_keeps_old_keys_and_adds_idle_monitor(self):
        doc = serve_main.resources_doc()
        for key in ("ram_free_bytes", "vram_free_bytes", "cores", "alternatives"):
            self.assertIn(key, doc)
        self.assertIn("idle_monitor", doc)
        self.assertFalse(doc["idle_monitor"]["running"])
        json.dumps(doc)

    def test_set_monitor_swaps_and_stops_old(self):
        old = idle_daemon.get_monitor()
        new = idle_daemon.IdleMonitor(check=lambda r: {"run": True, "reason": "idle", "now": "01:00"})
        try:
            idle_daemon.set_monitor(new)
            new.tick()
            self.assertEqual(serve_main.resources_doc()["idle_monitor"]["last"]["reason"], "idle")
        finally:
            idle_daemon.set_monitor(old)


if __name__ == "__main__":
    unittest.main()
