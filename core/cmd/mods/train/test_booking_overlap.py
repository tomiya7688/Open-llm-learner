#!/usr/bin/env python3
# booking_overlap.find_overlaps の試験。同じ施設で時間が重なる組だけを返すことと、不正な入力の ValueError を確かめる。
import unittest

from booking_overlap import find_overlaps


class FindOverlapsTest(unittest.TestCase):
    # {"責務":{"FindOverlapsTest":"find_overlaps の重なりの判定と不正入力の扱いを試験する"},"フィールド":{}}

    def test_時間の重なる予約の組だけを返す(self):
        bookings = [
            {"facility": "体育館", "start": "09:00", "end": "11:00"},
            {"facility": "体育館", "start": "10:30", "end": "12:00"},
            {"facility": "会議室", "start": "10:00", "end": "11:00"},
            {"facility": "体育館", "start": "11:00", "end": "12:00"},
        ]
        # 体育館の 0 と 1、1 と 3 が重なる。0（〜11:00）と 3（11:00〜）は終了ちょうどの開始なので重ならない。会議室は施設が違う。
        self.assertEqual(find_overlaps(bookings), [(0, 1), (1, 3)])

    def test_重なる予約がなければ空のlistを返す(self):
        bookings = [
            {"facility": "体育館", "start": "09:00", "end": "10:00"},
            {"facility": "体育館", "start": "10:00", "end": "11:00"},
        ]
        self.assertEqual(find_overlaps(bookings), [])

    def test_不正な予約はValueError(self):
        # 時刻の形式が違う
        with self.assertRaises(ValueError):
            find_overlaps([{"facility": "体育館", "start": "9:00", "end": "10:00"}])
        # 開始が終了以上
        with self.assertRaises(ValueError):
            find_overlaps([{"facility": "体育館", "start": "10:00", "end": "10:00"}])
        # 施設名が空
        with self.assertRaises(ValueError):
            find_overlaps([{"facility": "", "start": "09:00", "end": "10:00"}])
        # 一覧が list でない
        with self.assertRaises(ValueError):
            find_overlaps("予約")


if __name__ == "__main__":
    unittest.main()
