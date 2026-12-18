import unittest

from neo_setting_int_range_check import neo_setting_int_range_check


class NeoSettingIntRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界値を確認する

    def test_inside_and_boundaries_are_ok(self):
        for value in (1, 5, 10):
            with self.subTest(value=value):
                self.assertEqual(
                    neo_setting_int_range_check(value, 1, 10),
                    {"ok": True, "problems": []},
                )

    # 拒否系: 範囲外、型違い、範囲の誤りを確認する

    def test_outside_range_reports_problem(self):
        for value in (0, 11):
            with self.subTest(value=value):
                self.assertEqual(
                    neo_setting_int_range_check(value, 1, 10),
                    {"ok": False, "problems": ["設定値が範囲外"]},
                )

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_setting_int_range_check(True, 0, 1)
        with self.assertRaises(TypeError):
            neo_setting_int_range_check(1, False, 1)
        with self.assertRaises(TypeError):
            neo_setting_int_range_check(1, 0, 2.0)

    def test_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_setting_int_range_check(1, 5, 4)


if __name__ == "__main__":
    unittest.main()
