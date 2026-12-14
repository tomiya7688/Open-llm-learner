# time_zone_tools の試験。時差の符号・小数の時差・日をまたぐ変換・範囲外・表にない名前を確かめる。
# {"責務":{"module":"time_zone_tools の公開関数を、標準ライブラリの unittest で試験する"},
#  "補足":"表は試験ごとに固定の辞書を使い、外部の時刻帯データに依存しない。"}
import unittest
from decimal import Decimal

import time_zone_tools

# 試験に使う UTC オフセットの表（夏時間は含めない）
TABLE = {
    "東京": 9,
    "ロンドン": 0,
    "ニューデリー": Decimal("5.5"),
    "カラカス": -4,
    "ケープタウン": 2,
    "Tokyo": 9,
}


# {"責務":{"TimeZoneToolsTest":"time_difference と convert_time の振る舞いを試験する"}}
class TimeZoneToolsTest(unittest.TestCase):

    # {"責務":{"test_difference_sign":"b が進んでいれば正、遅れていれば負になることを確かめる"}}
    def test_difference_sign(self):
        result = time_zone_tools.time_difference("東京", "ロンドン", TABLE)
        self.assertEqual(result["hours"], -9)
        result = time_zone_tools.time_difference("ロンドン", "東京", TABLE)
        self.assertEqual(result["hours"], 9)

    # {"責務":{"test_difference_decimal":"小数の時差（5.5 時間）を誤差なく返すことを確かめる"}}
    def test_difference_decimal(self):
        result = time_zone_tools.time_difference("東京", "ニューデリー", TABLE)
        self.assertEqual(result["hours"], Decimal("-3.5"))
        self.assertIn("3.5時間遅れています", result["display"])

    # {"責務":{"test_difference_display_text":"表示の 1 行が決められた文面になることを確かめる"}}
    def test_difference_display_text(self):
        result = time_zone_tools.time_difference("東京", "ロンドン", TABLE)
        self.assertEqual(result["display"], "東京から見てロンドンは9時間遅れています")
        result = time_zone_tools.time_difference("カラカス", "東京", TABLE)
        self.assertEqual(result["display"], "カラカスから見て東京は13時間進んでいます")

    # {"責務":{"test_difference_same_zone":"同じ時刻帯の差が 0 になり、同じ時刻と表示することを確かめる"}}
    def test_difference_same_zone(self):
        result = time_zone_tools.time_difference("東京", "Tokyo", TABLE)
        self.assertEqual(result["hours"], 0)
        self.assertEqual(result["display"], "東京とTokyoの時刻は同じです")

    # {"責務":{"test_name_normalization":"全角半角と空白の差を無視して名前を照合することを確かめる"}}
    def test_name_normalization(self):
        result = time_zone_tools.time_difference(" Ｔｏｋｙｏ ", "ロンドン", TABLE)
        self.assertEqual(result["hours"], -9)

    # {"責務":{"test_unknown_name_raises":"表にない名前は ValueError になることを確かめる"}}
    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            time_zone_tools.time_difference("東京", "大阪", TABLE)
        with self.assertRaises(ValueError):
            time_zone_tools.time_difference("", "東京", TABLE)

    # {"責務":{"test_convert_same_day":"日をまたがない変換の日の移動が 0 になることを確かめる"}}
    def test_convert_same_day(self):
        result = time_zone_tools.convert_time(10, 30, 9, 0)
        self.assertEqual(result, {"hour": 1, "minute": 30, "day_shift": 0})

    # {"責務":{"test_convert_previous_day":"変換先が前日になる場合に day_shift が -1 になることを確かめる"}}
    def test_convert_previous_day(self):
        result = time_zone_tools.convert_time(0, 15, 9, 0)
        self.assertEqual(result, {"hour": 15, "minute": 15, "day_shift": -1})

    # {"責務":{"test_convert_next_day":"変換先が翌日になる場合に day_shift が 1 になることを確かめる"}}
    def test_convert_next_day(self):
        result = time_zone_tools.convert_time(23, 45, 0, 9)
        self.assertEqual(result, {"hour": 8, "minute": 45, "day_shift": 1})

    # {"責務":{"test_convert_fractional_offset":"30 分単位の時差で分が正しく求まることを確かめる"}}
    def test_convert_fractional_offset(self):
        result = time_zone_tools.convert_time(10, 0, 0, Decimal("5.5"))
        self.assertEqual(result, {"hour": 15, "minute": 30, "day_shift": 0})
        result = time_zone_tools.convert_time(10, 0, 0, 5.75)
        self.assertEqual(result, {"hour": 15, "minute": 45, "day_shift": 0})

    # {"責務":{"test_convert_out_of_range":"時・分・オフセットの範囲外が ValueError になることを確かめる"}}
    def test_convert_out_of_range(self):
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(24, 0, 0, 0)
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(0, 60, 0, 0)
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(-1, 0, 0, 0)
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(True, 0, 0, 0)
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(0, 0, 15, 0)
        # 差が 24 時間を超える変換は、日の移動が 2 日になるので誤りにする
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(0, 0, -12, 14)

    # {"責務":{"test_convert_non_minute_gap":"1 分単位に割り切れない差が ValueError になることを確かめる"}}
    def test_convert_non_minute_gap(self):
        with self.assertRaises(ValueError):
            time_zone_tools.convert_time(0, 0, 0, Decimal("0.001"))

    # {"責務":{"test_offsets_table_validation":"辞書でない表や不正な値が ValueError になることを確かめる"}}
    def test_offsets_table_validation(self):
        with self.assertRaises(ValueError):
            time_zone_tools.time_difference("東京", "ロンドン", [9, 0])
        with self.assertRaises(ValueError):
            time_zone_tools.time_difference("東京", "ロンドン", {"東京": "9", "ロンドン": 0})
        with self.assertRaises(ValueError):
            time_zone_tools.time_difference("東京", "ロンドン", {"東京": float("nan"), "ロンドン": 0})


if __name__ == "__main__":
    unittest.main()
