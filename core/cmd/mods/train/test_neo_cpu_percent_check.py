import unittest

from neo_cpu_percent_check import check_cpu_percent


class CheckCpuPercentTest(unittest.TestCase):
    # 正常系: 段階ごとの代表値と戻り値の形を確認する

    def test_low_middle_high_levels(self):
        self.assertEqual(check_cpu_percent(12.5), {"ok": True, "problems": [], "level": "低"})
        self.assertEqual(check_cpu_percent(65.0), {"ok": True, "problems": [], "level": "中"})
        self.assertEqual(check_cpu_percent(95.0), {"ok": True, "problems": [], "level": "高"})

    def test_int_value_is_accepted(self):
        result = check_cpu_percent(40)
        self.assertTrue(result["ok"])
        self.assertEqual(result["level"], "低")

    # 境界値: 段階の切り替わりと範囲の両端を確認する

    def test_border_50_is_middle_and_49_9_is_low(self):
        self.assertEqual(check_cpu_percent(49.9)["level"], "低")
        self.assertEqual(check_cpu_percent(50.0)["level"], "中")

    def test_border_80_is_high_and_79_9_is_middle(self):
        self.assertEqual(check_cpu_percent(79.9)["level"], "中")
        self.assertEqual(check_cpu_percent(80.0)["level"], "高")

    def test_range_ends_are_accepted(self):
        self.assertEqual(check_cpu_percent(0.0)["level"], "低")
        self.assertEqual(check_cpu_percent(100.0)["level"], "高")

    # 拒否系: 範囲外・非有限の値は ok=False にして段階を空にする

    def test_out_of_range_returns_problem_and_empty_level(self):
        for value in (-0.1, 100.1):
            result = check_cpu_percent(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)
            self.assertEqual(result["level"], "")

    def test_nan_and_infinity_are_problems(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            result = check_cpu_percent(value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["level"], "")

    # 型エラー: bool や数値以外の型は TypeError にする

    def test_bool_and_non_number_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_cpu_percent(True)
        with self.assertRaises(TypeError):
            check_cpu_percent("50")
        with self.assertRaises(TypeError):
            check_cpu_percent(None)


if __name__ == "__main__":
    unittest.main()
