import unittest

from neo_ctx_fill_text import ctx_fill_text


class CtxFillTextTest(unittest.TestCase):
    # 正常系: 表示形式と割合の丸めを確認する

    def test_sample_value(self):
        self.assertEqual(ctx_fill_text(3000, 4096), "使用 3,000 / 4,096 トークン（73%）")

    def test_empty_usage_is_zero_percent(self):
        self.assertEqual(ctx_fill_text(0, 4096), "使用 0 / 4,096 トークン（0%）")

    def test_full_usage_is_hundred_percent(self):
        self.assertEqual(ctx_fill_text(4096, 4096), "使用 4,096 / 4,096 トークン（100%）")

    def test_half_usage(self):
        self.assertEqual(ctx_fill_text(2048, 4096), "使用 2,048 / 4,096 トークン（50%）")

    def test_one_third_rounds_down(self):
        self.assertEqual(ctx_fill_text(1, 3), "使用 1 / 3 トークン（33%）")

    def test_two_thirds_rounds_up(self):
        self.assertEqual(ctx_fill_text(2, 3), "使用 2 / 3 トークン（67%）")

    def test_exact_half_rounds_up(self):
        # 50.0 は整数の 50 のまま
        self.assertEqual(ctx_fill_text(1, 2), "使用 1 / 2 トークン（50%）")

    def test_tiny_fraction_rounds_to_one(self):
        # 0.5% は .5 を切り上げて 1%
        self.assertEqual(ctx_fill_text(1, 200), "使用 1 / 200 トークン（1%）")

    # 異常系: 範囲外と型違いを確認する

    def test_usage_over_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            ctx_fill_text(4097, 4096)

    def test_negative_usage_raises_value_error(self):
        with self.assertRaises(ValueError):
            ctx_fill_text(-1, 10)

    def test_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            ctx_fill_text(1, 0)

    def test_negative_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            ctx_fill_text(1, -5)

    def test_bool_usage_raises_type_error(self):
        with self.assertRaises(TypeError):
            ctx_fill_text(True, 10)

    def test_float_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            ctx_fill_text(1, 2.0)

    def test_str_usage_raises_type_error(self):
        with self.assertRaises(TypeError):
            ctx_fill_text("1", 10)

    def test_none_usage_raises_type_error(self):
        with self.assertRaises(TypeError):
            ctx_fill_text(None, 10)


if __name__ == "__main__":
    unittest.main()
