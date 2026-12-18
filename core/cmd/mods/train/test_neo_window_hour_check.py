import unittest

from neo_window_hour_check import neo_window_hour_check


class TestNeoWindowHourCheck(unittest.TestCase):
    # 正常系: 通常の窓の内と外を確かめる
    def test_inside_and_outside(self):
        self.assertEqual(neo_window_hour_check(9, 17, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_window_hour_check(9, 17, 20),
                         {"ok": False, "problems": ["学習の時間帯の外"]})

    # 境界: 開始は含み、終了は含まない
    def test_boundaries(self):
        self.assertTrue(neo_window_hour_check(9, 17, 9)["ok"])
        self.assertFalse(neo_window_hour_check(9, 17, 17)["ok"])

    # 正常系: 開始と終了が同じなら終日
    def test_all_day(self):
        for now in (0, 12, 23):
            self.assertTrue(neo_window_hour_check(5, 5, now)["ok"])

    # 正常系: 夜をまたぐ窓
    def test_wrap_window(self):
        self.assertTrue(neo_window_hour_check(22, 6, 23)["ok"])
        self.assertTrue(neo_window_hour_check(22, 6, 3)["ok"])
        self.assertFalse(neo_window_hour_check(22, 6, 12)["ok"])

    # 型エラー: bool と文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_window_hour_check(True, 5, 1)
        with self.assertRaises(TypeError):
            neo_window_hour_check(1, "5", 1)

    # 範囲外は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_window_hour_check(24, 5, 1)
        with self.assertRaises(ValueError):
            neo_window_hour_check(1, 5, -1)


if __name__ == "__main__":
    unittest.main()
