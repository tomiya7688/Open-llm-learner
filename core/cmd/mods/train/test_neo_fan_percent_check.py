import unittest

from neo_fan_percent_check import check_fan_percent


class CheckFanPercentTest(unittest.TestCase):
    # 正常系: 0 以上 100 以下が ok になることを確認する

    def test_zero_is_ok(self):
        self.assertEqual(check_fan_percent(0), {"ok": True, "problems": []})

    def test_hundred_is_ok(self):
        self.assertEqual(check_fan_percent(100), {"ok": True, "problems": []})

    def test_middle_is_ok(self):
        self.assertTrue(check_fan_percent(50)["ok"])

    def test_one_is_ok(self):
        self.assertTrue(check_fan_percent(1)["ok"])

    def test_ninety_nine_is_ok(self):
        self.assertTrue(check_fan_percent(99)["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(check_fan_percent(30)["problems"], [])

    def test_ok_flag_is_true_for_zero(self):
        self.assertIs(check_fan_percent(0)["ok"], True)

    def test_ok_flag_is_true_for_hundred(self):
        self.assertIs(check_fan_percent(100)["ok"], True)

    def test_typical_speed_is_ok(self):
        self.assertTrue(check_fan_percent(75)["ok"])

    # 異常系: 範囲外は problems、型違いは TypeError を確認する

    def test_minus_one_reports_out_of_range(self):
        self.assertEqual(check_fan_percent(-1), {"ok": False, "problems": ["範囲外"]})

    def test_101_reports_out_of_range(self):
        self.assertEqual(check_fan_percent(101), {"ok": False, "problems": ["範囲外"]})

    def test_large_negative_reports_out_of_range(self):
        self.assertFalse(check_fan_percent(-100)["ok"])

    def test_large_value_reports_out_of_range(self):
        self.assertFalse(check_fan_percent(1000)["ok"])

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_fan_percent(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_fan_percent(False)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_fan_percent("50")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_fan_percent(50.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_fan_percent(None)


if __name__ == "__main__":
    unittest.main()
