import unittest

from neo_idle_window_check import neo_idle_window_check


class NeoIdleWindowCheckTest(unittest.TestCase):
    # 正常系: 開始と終了が違えば ok になることを確認する

    def test_different_hours_are_ok(self):
        self.assertEqual(neo_idle_window_check(9, 17), {"ok": True, "problems": []})
        self.assertEqual(neo_idle_window_check(22, 6), {"ok": True, "problems": []})

    # 範囲境界: 0 と 23 は有効、同じ時刻は空の時間帯として問題にする

    def test_boundary_hours(self):
        self.assertEqual(neo_idle_window_check(0, 23), {"ok": True, "problems": []})
        self.assertEqual(neo_idle_window_check(23, 0), {"ok": True, "problems": []})

    def test_same_hour_is_empty(self):
        self.assertEqual(neo_idle_window_check(5, 5), {"ok": False, "problems": ["時間帯が空"]})
        self.assertEqual(neo_idle_window_check(0, 0), {"ok": False, "problems": ["時間帯が空"]})

    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_idle_window_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_idle_window_check(5, 24)

    # 型違い: bool と float は TypeError になることを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_idle_window_check(True, 5)
        with self.assertRaises(TypeError):
            neo_idle_window_check(5, False)
        with self.assertRaises(TypeError):
            neo_idle_window_check(5.0, 6)


if __name__ == "__main__":
    unittest.main()
