import unittest

from neo_power_limit_check import check_power_limit


class CheckPowerLimitTest(unittest.TestCase):
    # 正常系: 範囲内の代表値で ok=True と空の problems を確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(check_power_limit(250), {"ok": True, "problems": []})

    # 境界値: 上限と下限ちょうどは範囲内、一つ外は範囲外にする

    def test_lower_border_is_ok(self):
        self.assertEqual(check_power_limit(10), {"ok": True, "problems": []})

    def test_upper_border_is_ok(self):
        self.assertEqual(check_power_limit(1000), {"ok": True, "problems": []})

    def test_below_lower_border_has_problem(self):
        result = check_power_limit(9)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_above_upper_border_has_problem(self):
        result = check_power_limit(1001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_and_zero_have_problem(self):
        for value in (0, -50):
            result = check_power_limit(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型エラー: bool・float・None は TypeError にする

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_power_limit(True)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_power_limit(250.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_power_limit(None)


if __name__ == "__main__":
    unittest.main()
