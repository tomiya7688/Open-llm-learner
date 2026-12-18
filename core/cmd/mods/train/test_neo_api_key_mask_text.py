import unittest

from neo_api_key_mask_text import neo_api_key_mask_text


class NeoApiKeyMaskTextTest(unittest.TestCase):
    # 正常系: 長いキーの一部残しと短いキーの固定マスクを確認する

    def test_keeps_first_three_and_last_two(self):
        self.assertEqual(neo_api_key_mask_text("sk-abcdefgh"), "sk-******gh")

    def test_exactly_eight_characters(self):
        self.assertEqual(neo_api_key_mask_text("12345678"), "123***78")

    def test_short_key_is_fixed_mask(self):
        self.assertEqual(neo_api_key_mask_text("abc"), "****")
        self.assertEqual(neo_api_key_mask_text(""), "****")

    # 拒否系: 型違いを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_api_key_mask_text(None)
        with self.assertRaises(TypeError):
            neo_api_key_mask_text(12345678)


if __name__ == "__main__":
    unittest.main()
