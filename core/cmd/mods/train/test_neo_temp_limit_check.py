import unittest

from neo_temp_limit_check import neo_temp_limit_check


class NeoTempLimitCheckTest(unittest.TestCase):
    # 正常系: 過熱の判定と上限ちょうどの扱いを確認する

    def test_below_limit_is_ok(self):
        self.assertEqual(neo_temp_limit_check(60.0, 80.0), {"ok": True, "problems": []})

    def test_equal_to_limit_is_ok(self):
        self.assertEqual(neo_temp_limit_check(80.0, 80.0), {"ok": True, "problems": []})

    def test_above_limit_is_overheated(self):
        self.assertEqual(
            neo_temp_limit_check(80.5, 80.0), {"ok": False, "problems": ["過熱"]}
        )

    def test_int_values_above_limit(self):
        self.assertFalse(neo_temp_limit_check(90, 80)["ok"])

    def test_int_temp_with_float_limit_is_ok(self):
        self.assertTrue(neo_temp_limit_check(30, 80.0)["ok"])

    def test_negative_temp_is_ok(self):
        self.assertTrue(neo_temp_limit_check(-10.0, 0.0)["ok"])

    def test_slightly_above_limit_is_overheated(self):
        self.assertEqual(neo_temp_limit_check(100.0, 99.9)["problems"], ["過熱"])

    def test_result_has_only_ok_and_problems(self):
        self.assertEqual(set(neo_temp_limit_check(10.0, 20.0)), {"ok", "problems"})

    # 異常系: 有限性と型違いを確認する

    def test_rejects_nan_temp(self):
        with self.assertRaises(ValueError):
            neo_temp_limit_check(float("nan"), 80.0)

    def test_rejects_inf_limit(self):
        with self.assertRaises(ValueError):
            neo_temp_limit_check(70.0, float("inf"))

    def test_rejects_nan_limit(self):
        with self.assertRaises(ValueError):
            neo_temp_limit_check(70.0, float("nan"))

    def test_rejects_negative_inf_temp(self):
        with self.assertRaises(ValueError):
            neo_temp_limit_check(float("-inf"), 80.0)

    def test_rejects_bool_temp(self):
        with self.assertRaises(TypeError):
            neo_temp_limit_check(True, 80.0)

    def test_rejects_bool_limit(self):
        with self.assertRaises(TypeError):
            neo_temp_limit_check(70.0, False)

    def test_rejects_str_temp(self):
        with self.assertRaises(TypeError):
            neo_temp_limit_check("70", 80.0)

    def test_rejects_none_limit(self):
        with self.assertRaises(TypeError):
            neo_temp_limit_check(70.0, None)

    def test_rejects_list_temp(self):
        with self.assertRaises(TypeError):
            neo_temp_limit_check([70], 80.0)


if __name__ == "__main__":
    unittest.main()
