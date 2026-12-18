import unittest

from neo_timeout_range_check import neo_timeout_range_check


class NeoTimeoutRangeCheckTest(unittest.TestCase):
    # 正常系: 0 より大きく 3600 以下の範囲を確認する

    def test_accepts_one_second(self):
        self.assertEqual(neo_timeout_range_check(1.0), {"ok": True, "problems": []})

    def test_accepts_upper_bound_3600(self):
        self.assertTrue(neo_timeout_range_check(3600.0)["ok"])

    def test_accepts_small_positive(self):
        self.assertTrue(neo_timeout_range_check(0.001)["ok"])

    def test_accepts_int_3600(self):
        self.assertTrue(neo_timeout_range_check(3600)["ok"])

    def test_accepts_fraction_60_5(self):
        self.assertTrue(neo_timeout_range_check(60.5)["ok"])

    def test_accepts_half_second(self):
        self.assertTrue(neo_timeout_range_check(0.5)["ok"])

    def test_accepts_just_below_upper_bound(self):
        self.assertTrue(neo_timeout_range_check(3599.9)["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_timeout_range_check(10.0)["problems"], [])

    # 異常系: 範囲外、NaN、無限大、型違いを確認する

    def test_rejects_zero(self):
        result = neo_timeout_range_check(0.0)
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    def test_rejects_negative(self):
        self.assertFalse(neo_timeout_range_check(-1.0)["ok"])

    def test_rejects_just_above_upper_bound(self):
        self.assertFalse(neo_timeout_range_check(3600.1)["ok"])

    def test_rejects_large_value(self):
        self.assertFalse(neo_timeout_range_check(10000)["ok"])

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_timeout_range_check(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            neo_timeout_range_check(float("inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_timeout_range_check(True)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_timeout_range_check("10")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_timeout_range_check(None)


if __name__ == "__main__":
    unittest.main()
