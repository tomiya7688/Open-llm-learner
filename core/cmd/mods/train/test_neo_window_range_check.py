import unittest

from neo_window_range_check import window_range_check


class WindowRangeCheckTest(unittest.TestCase):
    # 正常系: 同日の時間帯と日付またぎの判定を確認する

    def test_same_day_window_is_ok(self):
        result = window_range_check(9, 17)
        self.assertEqual(result, {"ok": True, "problems": [], "crosses_midnight": False})

    def test_start_after_end_crosses_midnight(self):
        result = window_range_check(22, 6)
        self.assertTrue(result["ok"])
        self.assertTrue(result["crosses_midnight"])

    # 境界値: 0 時と 23 時の両端は有効とする

    def test_boundary_hours_are_ok(self):
        self.assertTrue(window_range_check(0, 23)["ok"])
        self.assertTrue(window_range_check(23, 0)["ok"])

    # 問題の検出: 同時刻と範囲外を problems に入れることを確認する

    def test_same_hour_is_a_problem(self):
        result = window_range_check(5, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertFalse(result["crosses_midnight"])

    def test_out_of_range_hours_are_problems(self):
        self.assertFalse(window_range_check(-1, 5)["ok"])
        self.assertFalse(window_range_check(5, 24)["ok"])

    def test_both_out_of_range_gives_two_problems(self):
        result = window_range_check(24, 25)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        # 範囲外の値同士は比べないので、日付またぎは False のまま
        self.assertFalse(result["crosses_midnight"])

    # 型エラー: bool・str・None を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            window_range_check(True, 5)
        with self.assertRaises(TypeError):
            window_range_check(9, "17")
        with self.assertRaises(TypeError):
            window_range_check(None, 5)


if __name__ == "__main__":
    unittest.main()
