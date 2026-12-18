import unittest

from neo_model_param_text import neo_model_param_text


class NeoModelParamTextTest(unittest.TestCase):
    # 正常系: M と B の表示を確かめる

    def test_million_scale(self):
        self.assertEqual(neo_model_param_text(1_500_000), "1.5 M")

    def test_billion_scale(self):
        self.assertEqual(neo_model_param_text(7_000_000_000), "7.0 B")

    def test_one_param(self):
        self.assertEqual(neo_model_param_text(1), "0.0 M")

    def test_round_half_up(self):
        # 1.25 M は .5 切り上げで 1.3 M
        self.assertEqual(neo_model_param_text(1_250_000), "1.3 M")

    def test_boundary_one_billion(self):
        self.assertEqual(neo_model_param_text(1_000_000_000), "1.0 B")

    def test_just_below_one_billion(self):
        self.assertEqual(neo_model_param_text(999_000_000), "999.0 M")

    # 型エラー

    def test_type_error_for_float(self):
        with self.assertRaises(TypeError):
            neo_model_param_text(1.5)

    def test_type_error_for_str(self):
        with self.assertRaises(TypeError):
            neo_model_param_text("1000")

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_model_param_text(True)

    def test_value_error_for_zero(self):
        with self.assertRaises(ValueError):
            neo_model_param_text(0)

    def test_value_error_for_negative(self):
        with self.assertRaises(ValueError):
            neo_model_param_text(-5)
