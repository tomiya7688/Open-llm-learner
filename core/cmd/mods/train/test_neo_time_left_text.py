# neo_time_left_text の試験。正常な残り時間の表示と拒否される値を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_time_left_text import time_left_line


# {"責務":{"TimeLeftLineTest":"time_left_line の「残り約」の表示と不正な値の拒否を確かめる"}}
class TimeLeftLineTest(unittest.TestCase):
    # 正常: 時間と分がある時は「残り約 2時間5分」
    def test_hours_and_minutes(self):
        self.assertEqual(time_left_line(125), "残り約 2時間5分")

    # 正常: 1 時間未満は「残り約 5分」、0 分も同じ形になる
    def test_minutes_only(self):
        self.assertEqual(time_left_line(5), "残り約 5分")
        self.assertEqual(time_left_line(0), "残り約 0分")

    # 拒否: 負の値は ValueError（minutes_text から伝わる）
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            time_left_line(-1)

    # 拒否: bool・float・文字列は TypeError（minutes_text から伝わる）
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            time_left_line(True)
        with self.assertRaises(TypeError):
            time_left_line(2.0)
        with self.assertRaises(TypeError):
            time_left_line("60")


if __name__ == "__main__":
    unittest.main()
