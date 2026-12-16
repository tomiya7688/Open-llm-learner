# V4135 時間帯（window）の不正な書式とゼロ長の時間帯の試験。外部通信はしない。
import unittest

import time_window as tw


# {"責務":{"WindowBoundaryTest":"時間帯の書式の不正とゼロ長の時間帯を、判定と読み取りの両方で拒否することを確かめる"}}
class WindowBoundaryTest(unittest.TestCase):
    # {"責務":{"test_zero_length_window_rejected":"開始と終了が同じ時間帯（ゼロ長）は判定と読み取りの両方で ValueError になることを確かめる"},
    #  "処理":["in_window(9, 9, 9) と parse_window の 09:00-09:00 が ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_zero_length_window_rejected(self):
        with self.assertRaises(ValueError):
            tw.in_window(9, 9, 9)
        with self.assertRaises(ValueError):
            tw.parse_window("09:00-09:00")

    # {"責務":{"test_malformed_window_text_rejected":"HH:MM-HH:MM の形に合わない文字列は ValueError になることを確かめる"},
    #  "処理":["空文字、1 桁の時、区切りの違い、ダッシュの違い、時だけの指定を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_malformed_window_text_rejected(self):
        for bad in ("", "9:00-10:00", "09:00 10:00", "09:00–17:00", "09-17", "09:00-17:00-18:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.parse_window(bad)

    # {"責務":{"test_non_string_window_rejected":"文字列でない入力は ValueError になることを確かめる"},
    #  "処理":["None と数値 900 を parse_window に渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_non_string_window_rejected(self):
        for bad in (None, 900):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.parse_window(bad)

    # {"責務":{"test_window_minutes_and_range_rejected":"分が 00 でない時と、時が 0〜23 の外の時は ValueError になることを確かめる"},
    #  "処理":["09:30-10:00 と 09:00-10:60 の分の違い、25:00-26:00 の時の範囲外を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_window_minutes_and_range_rejected(self):
        for bad in ("09:30-10:00", "09:00-10:60", "25:00-26:00", "09:00-24:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.parse_window(bad)

    # {"責務":{"test_window_fullwidth_digits_rejected":"全角数字の時間帯は ASCII の書式でないため ValueError になることを確かめる（全角数字の境界）"},
    #  "処理":["０９:００-１７:００ を parse_window に渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_window_fullwidth_digits_rejected(self):
        with self.assertRaises(ValueError):
            tw.parse_window("０９:００-１７:００")

    # {"責務":{"test_in_window_invalid_hour_rejected":"判定の時が範囲外・bool・整数でない時は ValueError になることを確かめる"},
    #  "処理":["in_window に 24、-1、True、9.0 を時として渡し、ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_in_window_invalid_hour_rejected(self):
        for bad in (24, -1, True, 9.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    tw.in_window(bad, 9, 17)

    # {"責務":{"test_valid_window_control":"正しい書式の時間帯は読み取れ、終了の時は含まないことを確かめる（対照）"},
    #  "処理":["09:00-17:00 を (9, 17) に読み、in_window で 16 は入り 17 は入らないことを確かめる"],"引数":{},"戻り値":[]}
    def test_valid_window_control(self):
        self.assertEqual(tw.parse_window("09:00-17:00"), (9, 17))
        self.assertTrue(tw.in_window(16, 9, 17))
        self.assertFalse(tw.in_window(17, 9, 17))


if __name__ == "__main__":
    unittest.main()
