# 時間枠の判定（time_split.decide_slice）の端の値の試験（U963）。月曜=0、日付をまたぐ時間帯、既定の時間帯（22:00〜06:00）の外を、区間の端で固定する。
# {"責務":{"module":"time_split の枠の端（開始を含み・終了を含まない）、曜日の繰り上がり、既定の時間帯の外の判定を固定する試験"},
#  "処理":["開始の 22:00 は枠の中、21:59 と 06:00 は枠の外","23:59 からの残りは日をまたいで 06:00 まで（21660 秒）","曜日は 0=月曜。days [0] の枠は火曜の 01:00 に続き、日曜の 23:00 には入らない","残りの余裕ちょうどで save_and_stop、1 秒分あれば run になる"],
#  "副作用":{"ファイル":"なし（時刻・曜日は引数で渡す）"}}
import unittest

import time_split

# 既定の時間帯（22:00〜06:00）。test_time_split.py の CFG と同じ値
CFG = {"idle_enabled": True, "idle_window_start": "22:00", "idle_window_end": "06:00"}
# 月曜だけの夜の枠（22:00 から翌 02:00）。日をまたぐ枠の確かめに使う
MON_NIGHT = {"idle_enabled": True, "idle_schedule": [{"days": [0], "start": "22:00", "end": "02:00"}]}


class TimeSplitEdgesTest(unittest.TestCase):
    # {"責務":{"test_default_window_start_is_inside":"既定の時間帯の開始 22:00 ちょうどは枠の中（残りは 8 時間）、その 1 分前は枠の外"}}
    def test_default_window_start_is_inside(self):
        self.assertEqual(time_split.remaining_seconds(CFG, 22 * 60), 8 * 3600)
        self.assertEqual(time_split.remaining_seconds(CFG, 22 * 60 - 1), 0)
        d = time_split.decide_slice(CFG, 22 * 60 - 1, total_steps=10)
        self.assertEqual((d["action"], d["evict"], d["reason"]), ("wait", True, "outside_window"))

    # {"責務":{"test_default_window_end_is_outside":"既定の時間帯の終了 06:00 は枠の外（05:59 までが枠の中）"}}
    def test_default_window_end_is_outside(self):
        self.assertEqual(time_split.remaining_seconds(CFG, 6 * 60), 0)
        self.assertEqual(time_split.remaining_seconds(CFG, 6 * 60 - 1), 60)
        d = time_split.decide_slice(CFG, 6 * 60, total_steps=10)
        self.assertEqual((d["action"], d["evict"]), ("wait", True))

    # {"責務":{"test_crossing_midnight_remaining":"23:59 から枠の終わり（翌日 06:00）まで 361 分（21660 秒）。日付をまたいでも 1 分ずつ数える"}}
    def test_crossing_midnight_remaining(self):
        self.assertEqual(time_split.remaining_seconds(CFG, 23 * 60 + 59), 361 * 60)
        self.assertEqual(time_split.remaining_seconds(CFG, 0), 6 * 3600)

    # {"責務":{"test_monday_is_zero":"曜日は 0=月曜。月曜の夜（22:00 から翌 02:00）の枠は、火曜（1）の 01:00 まで続く。日曜（6）の 23:00 は枠の外"}}
    def test_monday_is_zero(self):
        self.assertEqual(time_split.remaining_seconds(MON_NIGHT, 23 * 60, 0), 3 * 3600)
        self.assertEqual(time_split.remaining_seconds(MON_NIGHT, 1 * 60, 1), 3600)
        self.assertEqual(time_split.remaining_seconds(MON_NIGHT, 23 * 60, 6), 0)
        self.assertEqual(time_split.remaining_seconds(MON_NIGHT, 1 * 60, 0), 0)

    # {"責務":{"test_monday_night_rolls_into_tuesday":"月曜 23:59 からの残りは、火曜 02:00 まで 121 分（7260 秒）"}}
    def test_monday_night_rolls_into_tuesday(self):
        self.assertEqual(time_split.remaining_seconds(MON_NIGHT, 23 * 60 + 59, 0), 121 * 60)

    # {"責務":{"test_save_boundary_exact":"残りが余裕（60 秒）ちょうどなら 1 ステップも進めず save_and_stop。1 秒（ステップ 1 つ分）余れば run"}}
    def test_save_boundary_exact(self):
        # 05:59 は残り 60 秒。余裕 60 秒ちょうどなら進められるのは 0 ステップ
        d = time_split.decide_slice(CFG, 6 * 60 - 1, total_steps=10, running=True, seconds_per_step=1, margin_seconds=60)
        self.assertEqual((d["remaining_seconds"], d["action"], d["steps_this_slice"], d["evict"]), (60, "save_and_stop", 0, True))
        # 余裕が 59 秒なら、残り 1 秒分の 1 ステップだけ進める
        d = time_split.decide_slice(CFG, 6 * 60 - 1, total_steps=10, running=True, seconds_per_step=1, margin_seconds=59)
        self.assertEqual((d["action"], d["steps_this_slice"]), ("run", 1))

    # {"責務":{"test_window_start_slice_is_start":"開始ちょうど（22:00）で初回なら start、残りはその枠の 8 時間分"}}
    def test_window_start_slice_is_start(self):
        d = time_split.decide_slice(CFG, 22 * 60, total_steps=5, seconds_per_step=1, margin_seconds=0)
        self.assertEqual((d["action"], d["steps_this_slice"], d["remaining_seconds"]), ("start", 5, 8 * 3600))


if __name__ == "__main__":
    unittest.main()
