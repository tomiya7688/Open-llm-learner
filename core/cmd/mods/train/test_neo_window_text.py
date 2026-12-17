# neo_window_text の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_run_window_plan import run_windows
from neo_window_text import window_text


# 試験用の枠の辞書を作る（同じ日・0 時またぎ・終日の 3 種）
def _window(start_min: int, end_min: int, crosses: bool, minutes: int) -> dict:
    return {"start_min": start_min, "end_min": end_min, "crosses_midnight": crosses, "minutes": minutes}


# {"責務":{"WindowTextTest":"window_text の日本語の行、0 埋め、終日、不正・空の入力を確かめる"},
#  "処理":["同じ日・0 時またぎ・終日の行を確かめる","0 埋めと枠の境目を確かめる","空と不正な入力を確かめる"]}
class WindowTextTest(unittest.TestCase):
    # 正常: 同じ日の枠は「HH:MM から HH:MM まで」
    def test_same_day_window(self):
        self.assertEqual(window_text([_window(570, 1020, False, 450)]), ["09:30 から 17:00 まで"])

    # 正常: 0 時をまたぐ枠は「（日をまたぐ）」を付ける
    def test_window_crossing_midnight(self):
        self.assertEqual(window_text([_window(1320, 360, True, 480)]), ["22:00 から 06:00 まで（日をまたぐ）"])

    # 正常: minutes が 1440 の枠は「終日」
    def test_full_day_window(self):
        self.assertEqual(window_text([_window(0, 1439, False, 1440)]), ["終日"])

    # 正常: 0 埋めで 2 桁になる（00:05 と 23:59）
    def test_zero_padding(self):
        self.assertEqual(window_text([_window(5, 1439, False, 1434)]), ["00:05 から 23:59 まで"])

    # 正常: run_windows の戻り値をそのまま渡せる（0:00〜23:59 は終日ではなく 1439 分）
    def test_accepts_run_windows_output(self):
        plan = run_windows([(9, 30, 17, 0), (0, 0, 23, 59)])
        self.assertEqual(window_text(plan), ["09:30 から 17:00 まで", "00:00 から 23:59 まで"])

    # 空: 枠が無ければ []
    def test_empty_plan_gives_empty_list(self):
        self.assertEqual(window_text([]), [])

    # 不正: plan がリストでなければ TypeError
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            window_text(_window(0, 60, False, 60))

    # 不正: 枠が辞書でなければ TypeError
    def test_item_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            window_text([(0, 0, 1, 0)])

    # 不正: 必須鍵が欠けたら ValueError
    def test_missing_key_raises_value_error(self):
        window = _window(0, 60, False, 60)
        del window["minutes"]
        with self.assertRaises(ValueError):
            window_text([window])

    # 不正: 時刻が範囲の外なら ValueError
    def test_out_of_range_minute_raises_value_error(self):
        with self.assertRaises(ValueError):
            window_text([_window(1440, 60, False, 60)])

    # 不正: bool の時刻は TypeError
    def test_bool_minute_raises_type_error(self):
        with self.assertRaises(TypeError):
            window_text([_window(True, 60, False, 60)])

    # 不正: crosses_midnight が真偽値でなければ TypeError
    def test_non_bool_crossing_raises_type_error(self):
        with self.assertRaises(TypeError):
            window_text([_window(0, 60, 1, 60)])


if __name__ == "__main__":
    unittest.main()
