import unittest

from neo_data_split_check import neo_data_split_check


class NeoDataSplitCheckTest(unittest.TestCase):
    # 正常系: 合計が 1.0 かの判定を確かめる

    def test_ok_for_typical_split(self):
        self.assertEqual(neo_data_split_check(0.8, 0.1, 0.1), {"ok": True, "problems": []})

    def test_ok_for_integer_split(self):
        self.assertTrue(neo_data_split_check(1, 0, 0)["ok"])

    def test_ok_with_zero_parts(self):
        self.assertTrue(neo_data_split_check(0.0, 0.0, 1.0)["ok"])

    def test_ng_when_sum_is_low(self):
        self.assertEqual(
            neo_data_split_check(0.5, 0.2, 0.2),
            {"ok": False, "problems": ["割合の合計が 1 ではない"]},
        )

    def test_ng_when_sum_is_high(self):
        self.assertFalse(neo_data_split_check(0.8, 0.2, 0.2)["ok"])

    # 境界: 許容誤差 1e-6

    def test_ok_within_tolerance(self):
        self.assertTrue(neo_data_split_check(0.8, 0.1, 0.1 + 5e-7)["ok"])

    def test_ng_just_outside_tolerance(self):
        self.assertFalse(neo_data_split_check(0.8, 0.1, 0.1 + 1e-5)["ok"])

    # 型エラー・範囲エラー

    def test_type_error_for_str(self):
        with self.assertRaises(TypeError):
            neo_data_split_check("0.8", 0.1, 0.1)

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_split_check(True, 0.0, 0.0)

    def test_value_error_for_negative(self):
        with self.assertRaises(ValueError):
            neo_data_split_check(1.5, -0.5, 0.0)

    def test_value_error_for_nan(self):
        with self.assertRaises(ValueError):
            neo_data_split_check(float("nan"), 0.0, 1.0)

    def test_value_error_for_inf(self):
        with self.assertRaises(ValueError):
            neo_data_split_check(float("inf"), 0.0, 0.0)
