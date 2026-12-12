# 画面から空き時間の学習を始める・止める（U710）の試験。trainer の idle_start・idle_stop・idle_status を、画面の使い方の順に確かめる。
import os
import tempfile
import unittest

import idle_daemon
import trainer

START = {"op": "idle_start", "interval_seconds": 60, "os_readers": False}


# {"責務":{"IdleOpsTest":"既定は停止、押した時だけ動く、止めても状態が残る、の画面向けの振る舞いを確かめる"},
#  "補足":"各試験の前後で既定の常駐を止まった新しいものに戻す"}
class IdleOpsTest(unittest.TestCase):
    # {"責務":{"setUp":"既定の常駐を止まった新しいものへ差し替え、後始末で止める"}}
    def setUp(self):
        idle_daemon.set_monitor(idle_daemon.IdleMonitor())
        self.addCleanup(lambda: idle_daemon.set_monitor(idle_daemon.IdleMonitor()))

    # {"責務":{"_op":"op を名前で呼ぶ補助"},"引数":{"name":"op 名","extra":"要求の追加項目"},"戻り値":"op の結果"}
    def _op(self, name, **extra):
        return trainer.OPS[name](dict({"op": name}, **extra))

    # {"責務":{"test_stopped_by_default":"何も押さなければ止まったままで、スレッドも作られない"}}
    def test_stopped_by_default(self):
        st = self._op("idle_status")
        self.assertFalse(st["running"])
        self.assertEqual(st["ticks"], 0)
        self.assertFalse(idle_daemon.get_monitor().running())

    # {"責務":{"test_stop_without_start":"動いていない時の停止は何も壊さず、停止中の状態を返す"}}
    def test_stop_without_start(self):
        self.assertFalse(self._op("idle_stop")["running"])
        self.assertFalse(self._op("idle_stop")["running"])

    # {"責務":{"test_start_twice_replaces_monitor":"二度押しても常駐は 1 本だけで、設定が最後の値になる"}}
    def test_start_twice_replaces_monitor(self):
        self._op("idle_start", interval_seconds=60, os_readers=False)
        first = idle_daemon.get_monitor()
        st = self._op("idle_start", interval_seconds=120, os_readers=False)
        self.assertIsNot(first, idle_daemon.get_monitor())
        self.assertFalse(first.running())
        self.assertTrue(st["running"])
        self.assertEqual(st["interval_seconds"], 120.0)

    # {"責務":{"test_restart_cycle":"開始・停止・再開ができ、再開後も状態が読める"}}
    def test_restart_cycle(self):
        for _ in range(2):
            self.assertTrue(self._op("idle_start", interval_seconds=60, os_readers=False)["running"])
            self.assertFalse(self._op("idle_stop")["running"])
        self.assertFalse(self._op("idle_status")["running"])

    # {"責務":{"test_start_does_not_touch_pause_file":"開始しても pause_file を作らない（学習の一時停止へは接続しない）"}}
    def test_start_does_not_touch_pause_file(self):
        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "pause")
            self._op("idle_start", interval_seconds=60, os_readers=False, pause_file=pf)  # 未知の項目は使われない
            self._op("idle_stop")
            self.assertFalse(os.path.exists(pf))

    # {"責務":{"test_status_excludes_paths":"状態の辞書に pause_file のパスを含めない"}}
    def test_status_excludes_paths(self):
        st = self._op("idle_start", **{k: v for k, v in START.items() if k != "op"})
        self.assertNotIn("pause_file", st)
        self.assertNotIn("req", st)

    # {"責務":{"test_bad_start_keeps_stopped":"不正な値の開始は拒否され、常駐は止まったまま"}}
    def test_bad_start_keeps_stopped(self):
        for extra in ({"interval_seconds": 0}, {"idle_threshold_seconds": "5"}, {"idle_cpu_threshold_percent": -1}):
            with self.subTest(extra=extra):
                with self.assertRaises(trainer.InputError):
                    self._op("idle_start", **extra)
        self.assertFalse(self._op("idle_status")["running"])


if __name__ == "__main__":
    unittest.main()
