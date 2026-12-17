import unittest

from neo_top_p_check import check_top_p


class CheckTopPTest(unittest.TestCase):
    # 正常系: 一般的な値と上限の 1.0 が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(check_top_p(0.9), {"ok": True, "problems": []})

    def test_upper_bound_is_ok(self):
        self.assertEqual(check_top_p(1.0), {"ok": True, "problems": []})

    # 境界値: 0.0 は含まず、わずかに大きい値は含む

    def test_zero_is_problem(self):
        result = check_top_p(0.0)
        self.assertFalse(result["ok"])
        self.assertIn("0.0 より大きい", result["problems"][0])

    def test_small_positive_is_ok(self):
        self.assertTrue(check_top_p(0.0001)["ok"])

    def test_above_one_is_problem(self):
        result = check_top_p(1.01)
        self.assertFalse(result["ok"])
        self.assertIn("1.0 以下", result["problems"][0])

    def test_nan_is_problem(self):
        result = check_top_p(float("nan"))
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])

    # 拒否系: int・bool・文字列は TypeError にする

    def test_rejects_int_and_bool(self):
        with self.assertRaises(TypeError):
            check_top_p(1)
        with self.assertRaises(TypeError):
            check_top_p(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            check_top_p("0.9")


if __name__ == "__main__":
    unittest.main()
