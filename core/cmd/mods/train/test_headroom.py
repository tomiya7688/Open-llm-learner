#!/usr/bin/env python3
# 余力を残す実行の判定（U572）の試験。
# {"責務":{"module":"decide_headroom と apply_headroom_to_cfg の窓・余力率・上限・最低 1 を確かめる"},"引数":[],"戻り値":[],"副作用":"なし"}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headroom  # noqa: E402
import idle_window  # noqa: E402
import resources  # noqa: E402

GIB = 2**30
NIGHT = {"idle_enabled": True, "idle_window_start": "23:00", "idle_window_end": "06:00"}


class HeadroomTest(unittest.TestCase):
    # {"責務":{"HeadroomTest":"余力と時間帯の判定を確かめる"},"引数":[],"戻り値":[]}

    def test_outside_window_stops(self):
        d = headroom.decide_headroom(NIGHT, 12 * 60, 8, 0, 8 * GIB, 16 * GIB)
        self.assertEqual((d["action"], d["threads"], d["parallel"], d["pause"]), ("stop", 0, 0, True))

    def test_inside_window_wraps_midnight(self):
        d = headroom.decide_headroom(NIGHT, 2 * 60, 8, 0, 8 * GIB, 16 * GIB)
        self.assertEqual((d["action"], d["threads"]), ("run", 8))

    def test_disabled_ignores_window(self):
        d = headroom.decide_headroom({"idle_enabled": False, "idle_window_start": "23:00", "idle_window_end": "06:00"}, 12 * 60, 4, 0)
        self.assertEqual(d["action"], "run")

    def test_low_headroom_reduces_threads_min_one(self):
        d = headroom.decide_headroom({}, 0, 8, 6.5, 8 * GIB, 16 * GIB)
        self.assertEqual((d["action"], d["threads"], d["parallel"]), ("throttle", 1, 1))

    def test_never_exceeds_busy_threads(self):
        d = headroom.decide_headroom({"busy_threads": 2}, 0, 16, 0, 8 * GIB, 16 * GIB, max_parallel=1)
        self.assertEqual(d["threads"], 2)

    def test_parallel_limited_by_free_cores(self):
        d = headroom.decide_headroom({"busy_threads": 2}, 0, 8, 4, 8 * GIB, 16 * GIB, max_parallel=4)
        self.assertEqual((d["threads"], d["parallel"]), (1, 4))

    def test_no_cpu_headroom_pauses(self):
        d = headroom.decide_headroom({}, 0, 8, 8, 8 * GIB, 16 * GIB)
        self.assertEqual((d["action"], d["reason"], d["pause"]), ("pause", "no_cpu_headroom", True))

    def test_no_ram_headroom_pauses(self):
        d = headroom.decide_headroom({}, 0, 8, 0, 1 * GIB // 100, 16 * GIB)
        self.assertEqual((d["action"], d["reason"]), ("pause", "no_ram_headroom"))

    def test_unknown_values_do_not_stop(self):
        d = headroom.decide_headroom({}, 0)
        self.assertEqual((d["action"], d["threads"], d["parallel"]), ("run", 1, 1))

    def test_schedule_needs_weekday(self):
        cfg = {"idle_enabled": True, "idle_schedule": [{"days": [0], "start": "09:00", "end": "17:00"}]}
        self.assertEqual(headroom.decide_headroom(cfg, 10 * 60, 4, 0, weekday=0)["action"], "run")
        self.assertEqual(headroom.decide_headroom(cfg, 10 * 60, 4, 0, weekday=1)["action"], "stop")
        with self.assertRaises(idle_window.IdleWindowError):
            headroom.decide_headroom(cfg, 10 * 60, 4, 0)

    def test_bad_arguments(self):
        with self.assertRaises(ValueError):
            headroom.decide_headroom({"busy_threads": -1}, 0)
        with self.assertRaises(ValueError):
            headroom.decide_headroom({}, 0, max_parallel=0)
        with self.assertRaises(idle_window.IdleWindowError):
            headroom.decide_headroom({"idle_enabled": True, "idle_window_start": "23:00"}, 0)

    def test_pure_does_not_mutate_cfg(self):
        cfg = dict(NIGHT)
        headroom.decide_headroom(cfg, 0, 4, 0)
        self.assertEqual(cfg, NIGHT)


class ApplyHeadroomTest(unittest.TestCase):
    # {"責務":{"ApplyHeadroomTest":"判定を学習設定へ重ねる部分を確かめる"},"引数":[],"戻り値":[]}

    def test_throttle_sets_threads_within_user_limit(self):
        d = {"action": "throttle", "threads": 4, "parallel": 2, "reason": "low_headroom"}
        c = resources.apply_headroom_to_cfg({"threads": 2}, d)
        self.assertEqual((c["threads"], c["headroom_parallel"], c["headroom_action"]), (2, 2, "throttle"))

    def test_stop_keeps_threads_and_marks(self):
        d = {"action": "stop", "threads": 0, "parallel": 0, "reason": "outside_window"}
        cfg = {"threads": 3}
        c = resources.apply_headroom_to_cfg(cfg, d)
        self.assertEqual((c["threads"], c["headroom_action"], c["headroom_reason"]), (3, "stop", "outside_window"))
        self.assertNotIn("headroom_parallel", c)
        self.assertEqual(cfg, {"threads": 3})


if __name__ == "__main__":
    unittest.main()
