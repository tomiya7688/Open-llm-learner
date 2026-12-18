import unittest

from neo_tokens_per_sec_text_u8992 import neo_tokens_per_sec_text_u8992


class NeoTokensPerSecTextU8992Test(unittest.TestCase):
    # 正常系: 小数 1 桁の整形を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(neo_tokens_per_sec_text_u8992(12.34), "12.3 トークン/秒")
        self.assertEqual(neo_tokens_per_sec_text_u8992(5), "5.0 トークン/秒")

    def test_zero_is_allowed(self):
        self.assertEqual(neo_tokens_per_sec_text_u8992(0.0), "0.0 トークン/秒")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8992(-0.1)
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8992(float("nan"))
        with self.assertRaises(ValueError):
            neo_tokens_per_sec_text_u8992(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8992(True)
        with self.assertRaises(TypeError):
            neo_tokens_per_sec_text_u8992("10")


if __name__ == "__main__":
    unittest.main()
