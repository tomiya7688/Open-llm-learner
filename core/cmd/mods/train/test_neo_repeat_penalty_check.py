import unittest

from neo_repeat_penalty_check import check_repeat_penalty


class CheckRepeatPenaltyTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になることを確認する

    def test_accepts_values_in_range(self):
        for value in (1.0, 1.5, 2.0, 1):
            result = check_repeat_penalty(value)
            self.assertTrue(result["ok"])
            self.assertEqual(result["problems"], [])

    # 境界値: 1.0 と 2.0 は含み、その外側は問題にする

    def test_boundary_values(self):
        self.assertTrue(check_repeat_penalty(1.0)["ok"])
        self.assertTrue(check_repeat_penalty(2.0)["ok"])
        self.assertFalse(check_repeat_penalty(0.999999)["ok"])
        self.assertFalse(check_repeat_penalty(2.000001)["ok"])

    def test_reports_out_of_range_as_problem(self):
        result = check_repeat_penalty(0.5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0.5", result["problems"][0])

    def test_reports_above_maximum_as_problem(self):
        result = check_repeat_penalty(2.5)
        self.assertFalse(result["ok"])
        self.assertIn("2.5", result["problems"][0])

    # 型エラー: 数値以外と bool を拒否する

    def test_rejects_wrong_types(self):
        for value in ("1.2", None, True):
            with self.assertRaises(TypeError):
                check_repeat_penalty(value)

    # 値エラー: NaN と無限大を拒否する

    def test_rejects_nan_and_infinity(self):
        with self.assertRaises(ValueError):
            check_repeat_penalty(float("nan"))
        with self.assertRaises(ValueError):
            check_repeat_penalty(float("inf"))


if __name__ == "__main__":
    unittest.main()
