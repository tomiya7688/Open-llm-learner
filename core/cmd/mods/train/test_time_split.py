# 時間枠ごとの分割実行の判定の試験（U573）
import unittest

import idle_window
import time_split

CFG = {"idle_enabled": True, "idle_window_start": "22:00", "idle_window_end": "06:00"}


# {"責務":{"TimeSplitTest":"枠の内外・保存して停止・再開・拒否の試験"}}
class TimeSplitTest(unittest.TestCase):
    def test_inside_and_outside(self):
        self.assertEqual(time_split.remaining_seconds(CFG, 23 * 60), 7 * 3600)
        self.assertEqual(time_split.remaining_seconds(CFG, 12 * 60), 0)
        d = time_split.decide_slice(CFG, 12 * 60, total_steps=10)
        self.assertEqual((d["action"], d["evict"]), ("wait", True))

    def test_disabled_is_unbounded(self):
        self.assertIsNone(time_split.remaining_seconds({}, 600))
        d = time_split.decide_slice({}, 600, total_steps=5, seconds_per_step=2)
        self.assertEqual((d["action"], d["steps_this_slice"]), ("start", 5))

    def test_schedule_rolls_weekday(self):
        cfg = {"idle_enabled": True, "idle_schedule": [{"days": [0], "start": "22:00", "end": "02:00"}]}
        self.assertEqual(time_split.remaining_seconds(cfg, 23 * 60, 0), 3 * 3600)
        self.assertEqual(time_split.remaining_seconds(cfg, 23 * 60, 1), 0)
        with self.assertRaises(idle_window.IdleWindowError):
            time_split.remaining_seconds(cfg, 23 * 60)

    def test_stop_at_window_end(self):
        d = time_split.decide_slice(CFG, 5 * 60 + 59, steps_done=3, total_steps=10, running=True, seconds_per_step=30, margin_seconds=40)
        self.assertEqual((d["action"], d["evict"], d["steps_this_slice"]), ("save_and_stop", True, 0))
        d = time_split.decide_slice(CFG, 5 * 60 + 50, steps_done=3, total_steps=1000, running=True, seconds_per_step=30, margin_seconds=60)
        self.assertEqual((d["action"], d["steps_this_slice"]), ("run", 18))

    def test_resume_next_slice(self):
        d = time_split.decide_slice(CFG, 22 * 60, steps_done=40, total_steps=100, has_checkpoint=True)
        self.assertEqual(d["action"], "resume")
        d = time_split.decide_slice(CFG, 22 * 60, steps_done=0, total_steps=100, has_checkpoint=True)
        self.assertEqual(d["action"], "start")

    def test_done(self):
        self.assertEqual(time_split.decide_slice(CFG, 12 * 60, steps_done=10, total_steps=10)["action"], "done")

    def test_slice_seconds_caps(self):
        d = time_split.decide_slice(CFG, 23 * 60, total_steps=1000, seconds_per_step=10, margin_seconds=0, slice_seconds=100)
        self.assertEqual(d["steps_this_slice"], 10)

    def test_rejects_zero_or_negative_length(self):
        for bad in (0, -5, True, "x", float("inf")):
            with self.assertRaises(ValueError):
                time_split.decide_slice(CFG, 23 * 60, total_steps=5, slice_seconds=bad)
        with self.assertRaises(ValueError):
            time_split.decide_slice(CFG, 23 * 60, total_steps=5, seconds_per_step=0)
        with self.assertRaises(ValueError):
            time_split.decide_slice(CFG, 23 * 60, total_steps=0)
        with self.assertRaises(idle_window.IdleWindowError):  # 開始と終了が同じ（長さ 0 の枠）
            time_split.decide_slice(dict(CFG, idle_window_end="22:00"), 23 * 60, total_steps=5)

    def test_bad_margin(self):
        with self.assertRaises(ValueError):
            time_split.steps_for_slice(100, 1, -1, 5)


if __name__ == "__main__":
    unittest.main()
