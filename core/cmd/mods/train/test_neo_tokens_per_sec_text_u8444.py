import unittest

from neo_tokens_per_sec_text_u8444 import neo_tokens_per_sec_text_u8444


# 正常系の試験
class TestNeoTokensPerSecTextU8444(unittest.TestCase):
    # 100 トークンを 4 秒は 25.0
    def test_exact_rate(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(100, 4.0), "25.0 トークン/秒")

    # 10 トークンを 3 秒は 3.3（小数第 2 位以下を丸める）
    def test_rounds_to_one_decimal(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(10, 3.0), "3.3 トークン/秒")

    # 0 トークンは 0.0
    def test_zero_tokens(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(0, 1.0), "0.0 トークン/秒")

    # 1 トークンを 0.5 秒は 2.0
    def test_fractional_seconds(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(1, 0.5), "2.0 トークン/秒")

    # 秒数が int でも動く（7 ÷ 2 = 3.5）
    def test_int_seconds(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(7, 2), "3.5 トークン/秒")

    # 25 ÷ 10.0 は 2.5
    def test_another_exact(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(25, 10.0), "2.5 トークン/秒")

    # 3 ÷ 7.0 は 0.4285… なので 0.4
    def test_small_rate(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(3, 7.0), "0.4 トークン/秒")

    # 大きな値も桁が崩れない（1000 ÷ 0.5 = 2000.0）
    def test_large_rate(self):
        self.assertEqual(neo_tokens_per_sec_text_u8444(1000, 0.5), "2000.0 トークン/秒")


# 異常系の試験
class TestNeoTokensPerSecTextU8444Errors(unittest.TestCase):
    # 負のトークン数は ValueError
    def test_negative_tokens_value_error(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8444(-1, 1.0)

    # 秒数 0 は ValueError
    def test_zero_seconds_value_error(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8444(10, 0)

    # 負の秒数は ValueError
    def test_negative_seconds_value_error(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8444(10, -1.0)

    # NaN の秒数は ValueError
    def test_nan_seconds_value_error(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8444(10, float("nan"))

    # 無限大の秒数は ValueError
    def test_inf_seconds_value_error(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8444(10, float("inf"))

    # 小数のトークン数は TypeError
    def test_float_tokens_type_error(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8444(1.5, 1.0)

    # bool のトークン数は TypeError
    def test_bool_tokens_type_error(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8444(True, 1.0)

    # bool の秒数は TypeError
    def test_bool_seconds_type_error(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8444(10, True)

    # 文字列の秒数は TypeError
    def test_str_seconds_type_error(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8444(10, "2")

    # None のトークン数は TypeError
    def test_none_tokens_type_error(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8444(None, 1.0)


if __name__ == "__main__":
    unittest.main()
