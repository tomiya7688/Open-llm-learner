import unittest

from neo_window_wrap_check import neo_window_wrap_check


class TestNeoWindowWrapCheck(unittest.TestCase):
    # 正常系: 夜をまたぐ窓の内
    def test_inside_wrap_window(self):
        self.assertEqual(neo_window_wrap_check(22, 6, 23), {"ok": True, "problems": []})
        self.assertEqual(neo_window_wrap_check(22, 6, 0), {"ok": True, "problems": []})

    # 正常系: 夜をまたぐ窓の外
    def test_outside_wrap_window(self):
        self.assertEqual(neo_window_wrap_check(22, 6, 12),
                         {"ok": False, "problems": ["学習の時間帯の外"]})

    # 境界: 開始は含み、終了は含まない
    def test_boundaries(self):
        self.assertTrue(neo_window_wrap_check(22, 6, 22)["ok"])
        self.assertFalse(neo_window_wrap_check(22, 6, 6)["ok"])

    # 境界: 夜をまたがない窓（開始以下）は問題として返す
    def test_not_wrap(self):
        self.assertEqual(neo_window_wrap_check(6, 22, 10),
                         {"ok": False, "problems": ["夜をまたぐ窓ではない"]})

    # 型エラー: bool と float は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_window_wrap_check(False, 6, 1)
        with self.assertRaises(TypeError):
            neo_window_wrap_check(22, 6, 1.0)

    # 範囲外は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_window_wrap_check(22, 24, 1)
        with self.assertRaises(ValueError):
            neo_window_wrap_check(22, 6, -1)


if __name__ == "__main__":
    unittest.main()
