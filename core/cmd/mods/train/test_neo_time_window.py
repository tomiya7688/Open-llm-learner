# neo_time_window の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。
# 判断: 試験は同じフォルダの neo_time_window を import する（python3 -m unittest をこのフォルダで実行する前提）

import unittest

from neo_time_window import in_window


# {"責務":{"TestInWindow":"in_window の正常・不正・空の入力を確かめる"},
#  "処理":["日をまたがない枠の境界を確かめる","日をまたぐ枠を確かめる","終日の枠を確かめる","空の枠一覧を確かめる","不正な時刻・枠・型で例外が出ることを確かめる"],
#  "フィールド":{},
#  "補足":["unittest.TestCase を継承する"]}
class TestInWindow(unittest.TestCase):

    # 日をまたがない枠は、開始を含み終了を含まない
    def test_normal_window_boundaries(self):
        windows = [(9, 0, 10, 0)]
        self.assertTrue(in_window(9, 0, windows))
        self.assertTrue(in_window(9, 59, windows))
        self.assertFalse(in_window(10, 0, windows))
        self.assertFalse(in_window(8, 59, windows))

    # 複数の枠のどれかに入ればよい
    def test_any_window_matches(self):
        windows = [(9, 0, 10, 0), (14, 30, 15, 0)]
        self.assertTrue(in_window(14, 30, windows))
        self.assertFalse(in_window(12, 0, windows))

    # 日をまたぐ枠（22:00〜06:00）は、深夜側と早朝側の両方に入る
    def test_overnight_window(self):
        windows = [(22, 0, 6, 0)]
        self.assertTrue(in_window(22, 0, windows))
        self.assertTrue(in_window(23, 30, windows))
        self.assertTrue(in_window(0, 0, windows))
        self.assertTrue(in_window(5, 59, windows))
        self.assertFalse(in_window(6, 0, windows))
        self.assertFalse(in_window(12, 0, windows))

    # 開始と終了が同じ時刻の枠は終日
    def test_same_start_and_end_is_all_day(self):
        windows = [(7, 0, 7, 0)]
        self.assertTrue(in_window(0, 0, windows))
        self.assertTrue(in_window(7, 0, windows))
        self.assertTrue(in_window(23, 59, windows))

    # 境界の確かめ: 0:00 と 23:59 の入力を受け付ける
    def test_edge_clock_values(self):
        self.assertTrue(in_window(0, 0, [(0, 0, 1, 0)]))
        self.assertTrue(in_window(23, 58, [(23, 0, 23, 59)]))
        self.assertFalse(in_window(23, 59, [(23, 0, 23, 59)]))

    # tuple と list のどちらの枠も受け付ける
    def test_window_as_list_or_tuple(self):
        self.assertTrue(in_window(9, 30, [[9, 0, 10, 0]]))
        self.assertTrue(in_window(9, 30, ((9, 0, 10, 0),)))

    # 空の枠一覧は False
    def test_empty_windows_returns_false(self):
        self.assertFalse(in_window(9, 0, []))
        self.assertFalse(in_window(9, 0, ()))

    # 時が範囲外なら ValueError
    def test_hour_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            in_window(24, 0, [(0, 0, 1, 0)])
        with self.assertRaises(ValueError):
            in_window(-1, 0, [(0, 0, 1, 0)])

    # 分が範囲外なら ValueError
    def test_minute_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            in_window(9, 60, [(0, 0, 1, 0)])
        with self.assertRaises(ValueError):
            in_window(9, -1, [(0, 0, 1, 0)])

    # 枠の時刻が範囲外なら ValueError
    def test_window_value_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            in_window(9, 0, [(24, 0, 1, 0)])
        with self.assertRaises(ValueError):
            in_window(9, 0, [(0, 0, 1, 60)])

    # 枠の要素数が 4 でなければ ValueError
    def test_window_wrong_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            in_window(9, 0, [(9, 0, 10)])
        with self.assertRaises(ValueError):
            in_window(9, 0, [(9, 0, 10, 0, 0)])

    # 型違いは TypeError（時・分・枠・枠の要素・windows）
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            in_window("9", 0, [(0, 0, 1, 0)])
        with self.assertRaises(TypeError):
            in_window(9, 1.5, [(0, 0, 1, 0)])
        with self.assertRaises(TypeError):
            in_window(True, 0, [(0, 0, 1, 0)])
        with self.assertRaises(TypeError):
            in_window(9, 0, "0000")
        with self.assertRaises(TypeError):
            in_window(9, 0, [None])
        with self.assertRaises(TypeError):
            in_window(9, 0, [(0.0, 0, 1, 0)])


if __name__ == "__main__":
    unittest.main()
