# CLI の idle_start・idle_stop・idle_status の試験（U603）。serve と同じ idle_daemon の関数を呼ぶことを確かめる。
import unittest

import idle_daemon
import trainer


# {"責務":{"IdleCliOpsTest":"trainer.OPS の idle 3 op の状態と入力の拒否を確かめる"},
#  "補足":"各試験の前後で既定の常駐を止まった新しいものに戻す"}
class IdleCliOpsTest(unittest.TestCase):
    # {"責務":{"setUp":"既定の常駐を止まった新しいものへ差し替え、後始末で止める"}}
    def setUp(self):
        idle_daemon.set_monitor(idle_daemon.IdleMonitor())
        self.addCleanup(lambda: idle_daemon.set_monitor(idle_daemon.IdleMonitor()))

    # {"責務":{"test_registered":"3 つの op が OPS にある"}}
    def test_registered(self):
        for op in ("idle_start", "idle_stop", "idle_status"):
            self.assertIn(op, trainer.OPS)

    # {"責務":{"test_start_stop_status":"start で running、status で同じ状態、stop で止まる"}}
    def test_start_stop_status(self):
        self.assertFalse(trainer.OPS["idle_status"]({"op": "idle_status"})["running"])
        started = trainer.OPS["idle_start"]({"op": "idle_start", "interval_seconds": 60, "os_readers": False})
        self.assertTrue(started["running"])
        self.assertEqual(started["interval_seconds"], 60.0)
        self.assertTrue(trainer.OPS["idle_status"]({"op": "idle_status"})["running"])
        stopped = trainer.OPS["idle_stop"]({"op": "idle_stop"})
        self.assertFalse(stopped["running"])
        self.assertFalse(trainer.OPS["idle_status"]({"op": "idle_status"})["running"])

    # {"責務":{"test_rejects_bad_request":"辞書でない・空の要求は 3 op とも InputError"}}
    def test_rejects_bad_request(self):
        for op in ("idle_start", "idle_stop", "idle_status"):
            for bad in ([], "x", None, 3, {}):
                with self.subTest(op=op, bad=bad):
                    with self.assertRaises(trainer.InputError):
                        trainer.OPS[op](bad)

    # {"責務":{"test_start_rejects_bad_values":"範囲外の値は InputError になり、常駐は始まらない"}}
    def test_start_rejects_bad_values(self):
        for extra in ({"interval_seconds": 0.1}, {"idle_threshold_seconds": -1}, {"idle_cpu_threshold_percent": True}):
            with self.subTest(extra=extra):
                with self.assertRaises(trainer.InputError):
                    trainer.OPS["idle_start"]({"op": "idle_start", **extra})
        self.assertFalse(idle_daemon.status()["running"])


if __name__ == "__main__":
    unittest.main()
