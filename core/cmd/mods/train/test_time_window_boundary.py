# 時間帯の境界（time_window.in_window と parse_window・V4118）の試験。開始・終了ちょうど、日またぎ、不正な書式を確かめる。
import unittest

import time_window as tw


# {"責務":{"TimeWindowBoundaryTest":"時間帯の開始・終了ちょうど、真夜中をまたぐ時間帯、不正な指定が正しく判定されることを確かめる"}}
class TimeWindowBoundaryTest(unittest.TestCase):
    # {"責務":{"test_same_day_window_edges":"開始の時は含み、終了の時は含まないことを確かめる"},
    #  "処理":["9 時から 17 時の時間帯で、9 は入り、17 は入らず、8 と 16 の扱いを確かめる"],"引数":{},"戻り値":[]}
    def test_same_day_window_edges(self):
        self.assertTrue(tw.in_window(9, 9, 17))
        self.assertTrue(tw.in_window(16, 9, 17))
        self.assertFalse(tw.in_window(17, 9, 17))
        self.assertFalse(tw.in_window(8, 9, 17))

    # {"責務":{"test_overnight_window_edges":"22 時から 6 時の時間帯が、真夜中をまたいで正しく判定されることを確かめる"},
    #  "処理":["22・23・0・5 時が入り、6 時（終了ちょうど）と 21 時が入らないことを確かめる"],"引数":{},"戻り値":[]}
    def test_overnight_window_edges(self):
        for hour in (22, 23, 0, 5):
            with self.subTest(hour=hour):
                self.assertTrue(tw.in_window(hour, 22, 6))
        self.assertFalse(tw.in_window(6, 22, 6))
        self.assertFalse(tw.in_window(21, 22, 6))

    # {"責務":{"test_overnight_window_is_complement_of_day_window":"日またぎの時間帯が、逆向きの時間帯の補集合になることを確かめる"},
    #  "処理":["0〜23 時の全てについて、in_window(h, 22, 6) と in_window(h, 6, 22) が反対の結果になるか確かめる"],"引数":{},"戻り値":[]}
    def test_overnight_window_is_complement_of_day_window(self):
        for hour in range(24):
            with self.subTest(hour=hour):
                self.assertNotEqual(tw.in_window(hour, 22, 6), tw.in_window(hour, 6, 22))

    # {"責務":{"test_in_window_rejects_invalid_input":"範囲外・bool・int でない時と、開始と終了が同じ時を ValueError にすることを確かめる"},
    #  "処理":["時 24・-1、bool、文字列を渡す","開始と終了が同じ時を渡す"],"引数":{},"戻り値":[]}
    def test_in_window_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            tw.in_window(24, 9, 17)
        with self.assertRaises(ValueError):
            tw.in_window(-1, 9, 17)
        with self.assertRaises(ValueError):
            tw.in_window(True, 9, 17)
        with self.assertRaises(ValueError):
            tw.in_window("9", 9, 17)
        with self.assertRaises(ValueError):
            tw.in_window(9, 0, 24)
        with self.assertRaises(ValueError):
            tw.in_window(9, 9, 9)

    # {"責務":{"test_parse_window_valid_forms":"正しい書式が開始の時と終了の時の tuple になり、前後の空白を除くことを確かめる"},
    #  "処理":["22:00-06:00・09:00-17:00・23:00-00:00 の結果を確かめる","前後に空白がある形も同じ結果になるか確かめる"],"引数":{},"戻り値":[]}
    def test_parse_window_valid_forms(self):
        self.assertEqual(tw.parse_window("22:00-06:00"), (22, 6))
        self.assertEqual(tw.parse_window("09:00-17:00"), (9, 17))
        self.assertEqual(tw.parse_window("23:00-00:00"), (23, 0))
        self.assertEqual(tw.parse_window("  22:00-06:00  "), (22, 6))

    # {"責務":{"test_parse_window_rejects_bad_format":"形・分・時の範囲・同じ時刻・型が不正な指定を ValueError にすることを確かめる"},
    #  "処理":["9:00-17:00（時が 1 桁）・22:00 - 06:00（空白）・09:30-17:00（分が 30）を拒否する",
    #          "24:00 や 25:00 の時を拒否する","開始と終了が同じ 22:00-22:00 を拒否する","str 以外（None・tuple）を拒否する"],
    #  "引数":{},"戻り値":[]}
    def test_parse_window_rejects_bad_format(self):
        for bad in ("9:00-17:00", "22:00 - 06:00", "09:30-17:00", "09:00-17:30", "22:00", "22:00-06:00-07:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.parse_window(bad)
        for bad in ("24:00-06:00", "25:00-06:00", "22:00-24:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.parse_window(bad)
        with self.assertRaises(ValueError):
            tw.parse_window("22:00-22:00")
        with self.assertRaises(ValueError):
            tw.parse_window(None)
        with self.assertRaises(ValueError):
            tw.parse_window(("22:00", "06:00"))


if __name__ == "__main__":
    unittest.main()
