# 時間帯の判定と指定の読み取り（time_window.py・U3714）の試験。
import unittest

import time_window as tw


# {"責務":{"TimeWindowTest":"真夜中をまたぐ時間帯、通常の時間帯、指定文字列の読み取りと拒否を確かめる"}}
class TimeWindowTest(unittest.TestCase):
    # {"責務":{"test_wrap_past_midnight":"22 時から 6 時の時間帯が真夜中をまたいで判定されることを確かめる"},
    #  "処理":["22・23・0・5 時は入り、6・12 時は入らないか確かめる"],"引数":{},"戻り値":[]}
    def test_wrap_past_midnight(self):
        for hour in (22, 23, 0, 5):
            self.assertTrue(tw.in_window(hour, 22, 6), hour)
        for hour in (6, 12, 21):
            self.assertFalse(tw.in_window(hour, 22, 6), hour)

    # {"責務":{"test_normal_window":"通常の時間帯（終了の時は含まない）を確かめる"},
    #  "処理":["9 時から 17 時で、9 は入り 17 は入らないか確かめる"],"引数":{},"戻り値":[]}
    def test_normal_window(self):
        self.assertTrue(tw.in_window(9, 9, 17))
        self.assertTrue(tw.in_window(16, 9, 17))
        self.assertFalse(tw.in_window(17, 9, 17))
        self.assertFalse(tw.in_window(8, 9, 17))

    # {"責務":{"test_start_equals_end_rejected":"開始と終了が同じ時に拒否されることを確かめる"},
    #  "処理":["in_window と parse_window に同じ時を与える"],"引数":{},"戻り値":[]}
    def test_start_equals_end_rejected(self):
        with self.assertRaises(ValueError):
            tw.in_window(3, 5, 5)
        with self.assertRaises(ValueError):
            tw.parse_window("05:00-05:00")

    # {"責務":{"test_out_of_range_hours_rejected":"範囲外・bool・int でない時が拒否されることを確かめる"},
    #  "処理":["24・-1・True・1.0 を与える"],"引数":{},"戻り値":[]}
    def test_out_of_range_hours_rejected(self):
        for bad in (24, -1, True, 1.0, "3"):
            with self.assertRaises(ValueError):
                tw.in_window(bad, 1, 2)
            with self.assertRaises(ValueError):
                tw.in_window(3, bad, 2)
            with self.assertRaises(ValueError):
                tw.in_window(3, 1, bad)

    # {"責務":{"test_parse_window_ok":"HH:MM-HH:MM の正しい文字列が開始と終了の時に分かれることを確かめる"},
    #  "処理":["22:00-06:00 と 09:00-17:00 を読む"],"引数":{},"戻り値":[]}
    def test_parse_window_ok(self):
        self.assertEqual(tw.parse_window("22:00-06:00"), (22, 6))
        self.assertEqual(tw.parse_window(" 09:00-17:00 "), (9, 17))

    # {"責務":{"test_parse_window_rejects_minutes":":00 以外の分と不正な形が拒否されることを確かめる"},
    #  "処理":["22:30-06:00・22:00-06:15 と形の違う文字列を与える"],"引数":{},"戻り値":[]}
    def test_parse_window_rejects_minutes(self):
        for bad in ("22:30-06:00", "22:00-06:15", "22-06", "2:00-6:00", "24:00-01:00", "22:00 06:00", ""):
            with self.assertRaises(ValueError):
                tw.parse_window(bad)

    # {"責務":{"test_parse_window_non_str_rejected":"文字列以外が拒否されることを確かめる"},
    #  "処理":["None と int を与える"],"引数":{},"戻り値":[]}
    def test_parse_window_non_str_rejected(self):
        with self.assertRaises(ValueError):
            tw.parse_window(None)
        with self.assertRaises(ValueError):
            tw.parse_window(2200)


if __name__ == "__main__":
    unittest.main()
