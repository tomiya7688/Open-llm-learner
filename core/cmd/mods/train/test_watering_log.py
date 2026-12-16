"""watering_log の試験。"""

import unittest

from watering_log import next_watering


class TestWateringLog(unittest.TestCase):
    # うるう年をまたぐ日付を正しく返す
    def test_うるう年をまたぐ日付を正しく返す(self):
        # 2028 年はうるう年なので 2 月 29 日がある
        self.assertEqual(next_watering("2028-02-28", 1), "2028-02-29")
        self.assertEqual(next_watering("2028-02-29", 1), "2028-03-01")
        # 2027 年は平年なので 2 月 28 日の次は 3 月 1 日
        self.assertEqual(next_watering("2027-02-28", 1), "2027-03-01")
        # 年をまたぐ間隔も正しく返す
        self.assertEqual(next_watering("2028-12-20", 14), "2029-01-03")

    # 間隔が 0 以下や bool の時は ValueError にする
    def test_不正な間隔はValueErrorで拒否する(self):
        for interval in (0, -1, True, 1.5, "7"):
            with self.subTest(interval=interval):
                with self.assertRaises(ValueError):
                    next_watering("2028-01-01", interval)

    # 不正な日付は ValueError にする
    def test_不正な日付はValueErrorで拒否する(self):
        bad_dates = ["2027-02-29", "2028-13-01", "2028-1-1", "2028/01/01", "", None, 20280101]
        for last in bad_dates:
            with self.subTest(last=last):
                with self.assertRaises(ValueError):
                    next_watering(last, 1)

    # 9999 年を超える場合は ValueError にする
    def test_年の範囲を超える場合はValueErrorにする(self):
        with self.assertRaises(ValueError):
            next_watering("9999-12-31", 1)


if __name__ == "__main__":
    unittest.main()
