import unittest

from neo_gpu_percent_check import check_gpu_percent


class CheckGpuPercentTest(unittest.TestCase):
    # 正常系: 段階ごとの代表値と戻り値の形を確認する

    def test_four_levels_with_representative_values(self):
        self.assertEqual(check_gpu_percent(10.0), {"ok": True, "problems": [], "level": "低"})
        self.assertEqual(check_gpu_percent(50.0), {"ok": True, "problems": [], "level": "中"})
        self.assertEqual(check_gpu_percent(80.0), {"ok": True, "problems": [], "level": "高"})
        self.assertEqual(check_gpu_percent(95.0), {"ok": True, "problems": [], "level": "最高"})

    def test_int_value_is_accepted(self):
        result = check_gpu_percent(100)
        self.assertTrue(result["ok"])
        self.assertEqual(result["level"], "最高")

    # 境界値: 各段階の切り替わりを確認する

    def test_border_30_is_middle_and_29_9_is_low(self):
        self.assertEqual(check_gpu_percent(29.9)["level"], "低")
        self.assertEqual(check_gpu_percent(30.0)["level"], "中")

    def test_border_70_is_high_and_69_9_is_middle(self):
        self.assertEqual(check_gpu_percent(69.9)["level"], "中")
        self.assertEqual(check_gpu_percent(70.0)["level"], "高")

    def test_border_90_is_top_and_89_9_is_high(self):
        self.assertEqual(check_gpu_percent(89.9)["level"], "高")
        self.assertEqual(check_gpu_percent(90.0)["level"], "最高")

    def test_range_ends_are_accepted(self):
        self.assertEqual(check_gpu_percent(0.0)["level"], "低")
        self.assertEqual(check_gpu_percent(100.0)["level"], "最高")

    # 拒否系: 範囲外・非有限の値は ok=False にして段階を空にする

    def test_out_of_range_returns_problem_and_empty_level(self):
        for value in (-1.0, 100.5):
            result = check_gpu_percent(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)
            self.assertEqual(result["level"], "")

    def test_nan_is_problem(self):
        result = check_gpu_percent(float("nan"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["level"], "")

    # 型エラー: bool や数値以外の型は TypeError にする

    def test_bool_and_non_number_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_gpu_percent(False)
        with self.assertRaises(TypeError):
            check_gpu_percent([50])
        with self.assertRaises(TypeError):
            check_gpu_percent(None)


if __name__ == "__main__":
    unittest.main()
