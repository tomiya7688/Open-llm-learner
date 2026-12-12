# 常駐の監視と GPU の確認（U601）の試験。偽の modes と偽の判定だけを使い、ネットワークも GPU も使わない。
import unittest

import idle_daemon


# {"責務":{"FakeModes":"poll_gpu の呼び出し回数と、GPU 使用中（yielded）を持つ偽の資源制御"},"フィールド":{"calls":"poll_gpu の呼び出し回数","yielded":"GPU 使用中か"}}
class FakeModes:
    # {"責務":{"__init__":"使用中かどうかを決めて作る"},"引数":{"busy":"GPU 使用中なら True"}}
    def __init__(self, busy=False):
        self.calls = 0
        self.yielded = busy

    # {"責務":{"poll_gpu":"呼び出しを数える"},"戻り値":{"action":"unchanged"}}
    def poll_gpu(self):
        self.calls += 1
        return "unchanged"


# {"責務":{"idle_ok":"窓が開いている偽の判定結果を返す"},"引数":{"req":"要求（使わない）"},"戻り値":{"doc":"run が True の辞書"}}
def idle_ok(req):
    return {"run": True, "reason": "idle", "now": "12:00"}


class TestIdleGpuPoll(unittest.TestCase):
    def test_tick_polls_gpu_once_per_tick(self):
        modes = FakeModes()
        mon = idle_daemon.IdleMonitor(check=idle_ok, modes=modes)
        mon.tick()
        self.assertEqual(modes.calls, 1)
        mon.tick()
        self.assertEqual(modes.calls, 2)

    def test_no_modes_calls_nothing_and_keeps_result(self):
        mon = idle_daemon.IdleMonitor(check=idle_ok)
        self.assertIsNone(mon.modes)
        self.assertEqual(mon.tick(), {"run": True, "reason": "idle", "now": "12:00"})
        self.assertEqual(mon.status()["errors"], 0)

    def test_gpu_busy_closes_window(self):
        mon = idle_daemon.IdleMonitor(check=idle_ok, modes=FakeModes(busy=True))
        result = mon.tick()
        self.assertFalse(result["run"])
        self.assertEqual(result["reason"], "gpu_busy")
        self.assertEqual(mon.status()["last"]["reason"], "gpu_busy")

    def test_gpu_free_keeps_window_open(self):
        mon = idle_daemon.IdleMonitor(check=idle_ok, modes=FakeModes(busy=False))
        self.assertTrue(mon.tick()["run"])

    def test_poll_failure_is_counted_as_error(self):
        class Broken(FakeModes):
            def poll_gpu(self):
                raise RuntimeError("x")

        mon = idle_daemon.IdleMonitor(check=idle_ok, modes=Broken())
        self.assertIsNone(mon.tick())
        self.assertEqual(mon.status()["errors"], 1)


if __name__ == "__main__":
    unittest.main()
