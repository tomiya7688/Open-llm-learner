# test_neo_window_next の試験。正常系と拒否系を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_window_next import minutes_until_window


# {"責務": {"MinutesUntilWindowTest": "minutes_until_window の当日・翌日の判定、境界、型違い、範囲外を確かめる"},
#  "処理": ["開始が後なら当日の差になることを確かめる", "開始が前なら翌日の差になることを確かめる", "同時刻は 1440 分になることを確かめる", "bool・範囲外が例外になることを確かめる"]}
class MinutesUntilWindowTest(unittest.TestCase):
    # 正常: 開始時刻が現在より後なら、当日の差になる
    def test_same_day_window(self):
        self.assertEqual(minutes_until_window(9, 30, 10), 30)
        self.assertEqual(minutes_until_window(0, 0, 23), 23 * 60)

    # 正常: 開始時刻が現在以前なら、翌日の差になる。23 時 59 分から 0 時は 1 分
    def test_next_day_window(self):
        self.assertEqual(minutes_until_window(23, 59, 0), 1)
        self.assertEqual(minutes_until_window(10, 15, 9), 9 * 60 + 60 * 24 - 10 * 60 - 15)

    # 正常: 同時刻（分 0）は翌日扱いで 1440 分
    def test_same_hour_is_next_day(self):
        self.assertEqual(minutes_until_window(10, 0, 10), 1440)

    # 拒否: bool や文字列は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            minutes_until_window(True, 0, 1)
        with self.assertRaises(TypeError):
            minutes_until_window(1, "0", 2)

    # 拒否: 範囲外の時・分は ValueError
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            minutes_until_window(24, 0, 1)
        with self.assertRaises(ValueError):
            minutes_until_window(1, 60, 2)
        with self.assertRaises(ValueError):
            minutes_until_window(1, 0, -1)


if __name__ == "__main__":
    unittest.main()
