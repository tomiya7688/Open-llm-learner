# 曜日ごとの時間帯と再開までの待ち時間（U513）の境界値の試験。
import os
import tempfile
import unittest

import idle_window as iw

WEEKDAY_NIGHT = [{"days": [0, 1, 2, 3, 4], "start": "22:00", "end": "06:00"}]  # 平日の夜（日またぎ）


def m(hhmm):
    return iw.parse_hhmm(hhmm)


class TestSchedule(unittest.TestCase):
    def test_same_day_slot_boundaries(self):
        s = [{"days": [2], "start": "09:00", "end": "17:00"}]
        self.assertFalse(iw.in_schedule(m("08:59"), 2, s))
        self.assertTrue(iw.in_schedule(m("09:00"), 2, s))
        self.assertTrue(iw.in_schedule(m("16:59"), 2, s))
        self.assertFalse(iw.in_schedule(m("17:00"), 2, s))
        self.assertFalse(iw.in_schedule(m("12:00"), 3, s))

    def test_overnight_slot_belongs_to_start_day(self):
        s = WEEKDAY_NIGHT
        self.assertTrue(iw.in_schedule(m("22:00"), 4, s))   # 金曜の夜
        self.assertTrue(iw.in_schedule(m("05:59"), 5, s))   # 土曜の朝は金曜の枠の続き
        self.assertFalse(iw.in_schedule(m("06:00"), 5, s))
        self.assertFalse(iw.in_schedule(m("23:00"), 5, s))  # 土曜の夜は枠外
        self.assertFalse(iw.in_schedule(m("03:00"), 0, s))  # 月曜の朝は日曜の枠が無いので枠外
        self.assertTrue(iw.in_schedule(m("03:00"), 1, s))
        self.assertFalse(iw.in_schedule(m("21:59"), 0, s))

    def test_sunday_wraps_to_monday(self):
        s = [{"days": [6], "start": "23:00", "end": "01:00"}]
        self.assertTrue(iw.in_schedule(m("00:30"), 0, s))
        self.assertFalse(iw.in_schedule(m("01:00"), 0, s))

    def test_invalid_inputs(self):
        for bad in ([], "x", [1], [{"days": [], "start": "01:00", "end": "02:00"}], [{"days": [7], "start": "01:00", "end": "02:00"}],
                    [{"days": [True], "start": "01:00", "end": "02:00"}], [{"days": [1], "start": "01:00", "end": "01:00"}],
                    [{"days": [1], "start": "1:00", "end": "02:00"}]):
            with self.assertRaises(iw.IdleWindowError):
                iw.in_schedule(0, 1, bad)
        with self.assertRaises(iw.IdleWindowError):
            iw.in_schedule(0, 7, WEEKDAY_NIGHT)

    def test_decide_default_has_no_restriction(self):
        out = iw.decide({"idle_enabled": True}, m("12:00"), 1000)
        self.assertEqual(out, {"run": True, "reason": "idle"})

    def test_decide_with_schedule(self):
        cfg = {"idle_enabled": True, "idle_schedule": WEEKDAY_NIGHT}
        self.assertEqual(iw.decide(cfg, m("23:00"), 1000, weekday=1)["reason"], "idle")
        self.assertEqual(iw.decide(cfg, m("23:00"), 1000, weekday=6)["reason"], "outside_window")
        self.assertEqual(iw.decide(cfg, m("12:00"), 1000, weekday=1)["reason"], "outside_window")

    def test_schedule_counts_as_window_for_window_only(self):
        cfg = {"idle_enabled": True, "idle_schedule": WEEKDAY_NIGHT, "idle_allow_without_detection": True}
        self.assertEqual(iw.decide(cfg, m("23:00"), None, weekday=1)["reason"], "window_only")

    def test_schedule_and_plain_window_both_apply(self):
        cfg = {"idle_enabled": True, "idle_schedule": WEEKDAY_NIGHT, "idle_window_start": "23:00", "idle_window_end": "05:00"}
        self.assertEqual(iw.decide(cfg, m("22:30"), 1000, weekday=1)["reason"], "outside_window")
        self.assertEqual(iw.decide(cfg, m("23:30"), 1000, weekday=1)["reason"], "idle")

    def test_check_weekday_from_request(self):
        req = {"enabled": True, "now": "23:00", "idle_seconds": 1000, "idle_schedule": WEEKDAY_NIGHT}
        self.assertTrue(iw.idle_window_check(dict(req, weekday=0))["run"])
        self.assertFalse(iw.idle_window_check(dict(req, weekday=5))["run"])


class TestResumeWait(unittest.TestCase):
    CFG = {"idle_enabled": True, "idle_threshold_seconds": 300, "idle_resume_wait_seconds": 120}

    def test_default_wait_is_zero(self):
        out = iw.decide({"idle_enabled": True}, 0, 300, resuming=True)
        self.assertEqual(out["reason"], "idle")

    def test_boundaries_when_resuming(self):
        self.assertEqual(iw.decide(self.CFG, 0, 299, resuming=True)["reason"], "user_active")
        self.assertEqual(iw.decide(self.CFG, 0, 300, resuming=True)["reason"], "resume_wait")
        self.assertEqual(iw.decide(self.CFG, 0, 419.9, resuming=True)["reason"], "resume_wait")
        self.assertEqual(iw.decide(self.CFG, 0, 420, resuming=True)["reason"], "idle")

    def test_wait_not_applied_when_not_resuming(self):
        self.assertTrue(iw.decide(self.CFG, 0, 300, resuming=False)["run"])

    def test_locked_ignores_wait(self):
        self.assertEqual(iw.decide(self.CFG, 0, 0, locked=True, resuming=True)["reason"], "locked")

    def test_invalid_wait(self):
        for bad in (-1, True, "3"):
            with self.assertRaises(iw.IdleWindowError):
                iw.decide(dict(self.CFG, idle_resume_wait_seconds=bad), 0, 1000)

    def test_check_uses_pause_file_as_resuming(self):
        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "pause")
            req = dict(self.CFG, enabled=True, now="12:00", idle_seconds=350, pause_file=pf)
            first = iw.idle_window_check(req)   # 印なし: 再開ではないので走る
            self.assertTrue(first["run"])
            iw.apply_pause(pf, False, origin="window")  # 停止中（窓が立てた印。U1317 で由来を書く）
            held = iw.idle_window_check(req)
            self.assertEqual(held["reason"], "resume_wait")
            self.assertTrue(os.path.exists(pf))
            req["idle_seconds"] = 420
            self.assertTrue(iw.idle_window_check(req)["run"])
            self.assertFalse(os.path.exists(pf))


if __name__ == "__main__":
    unittest.main()
