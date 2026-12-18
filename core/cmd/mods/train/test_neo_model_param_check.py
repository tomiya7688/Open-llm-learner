import unittest

from neo_model_param_check import neo_model_param_check


class NeoModelParamCheckTest(unittest.TestCase):
    # 正常系: 上限との比較を確かめる

    def test_ok_when_under_limit(self):
        self.assertEqual(neo_model_param_check(1_000, 2_000), {"ok": True, "problems": []})

    def test_ok_when_equal_to_limit(self):
        self.assertEqual(neo_model_param_check(2_000, 2_000), {"ok": True, "problems": []})

    def test_ng_when_over_limit(self):
        self.assertEqual(
            neo_model_param_check(3_000, 2_000),
            {"ok": False, "problems": ["パラメータ数が多すぎる"]},
        )

    # 境界: 1 の値

    def test_boundary_one_each(self):
        self.assertTrue(neo_model_param_check(1, 1)["ok"])

    def test_boundary_one_over(self):
        self.assertFalse(neo_model_param_check(2, 1)["ok"])

    # 型エラー

    def test_type_error_for_float_params(self):
        with self.assertRaises(TypeError):
            neo_model_param_check(1.0, 10)

    def test_type_error_for_str_limit(self):
        with self.assertRaises(TypeError):
            neo_model_param_check(1, "10")

    def test_type_error_for_bool_params(self):
        with self.assertRaises(TypeError):
            neo_model_param_check(True, 10)

    def test_type_error_for_bool_limit(self):
        with self.assertRaises(TypeError):
            neo_model_param_check(1, False)

    def test_value_error_for_zero_limit(self):
        with self.assertRaises(ValueError):
            neo_model_param_check(1, 0)

    def test_value_error_for_zero_params(self):
        with self.assertRaises(ValueError):
            neo_model_param_check(0, 10)
