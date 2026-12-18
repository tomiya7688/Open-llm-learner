import unittest

from neo_api_key_mask_text_u9015 import neo_api_key_mask_text_u9015


class NeoApiKeyMaskTextTest(unittest.TestCase):
    # 正常系: 先頭 4 字に伏せ字を付ける

    def test_shows_first_four_characters(self):
        self.assertEqual(neo_api_key_mask_text_u9015("sk-abcdef123"), "sk-a****")

    # 範囲境界: 4 字は全部伏せ、5 字は先頭 4 字だけ見せる

    def test_length_boundaries(self):
        self.assertEqual(neo_api_key_mask_text_u9015("abcd"), "****")
        self.assertEqual(neo_api_key_mask_text_u9015("abcde"), "abcd****")
        self.assertEqual(neo_api_key_mask_text_u9015(""), "****")

    # 拒否系: 型違い（bool を含む）は TypeError

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_api_key_mask_text_u9015(True)
        with self.assertRaises(TypeError):
            neo_api_key_mask_text_u9015(12345)


if __name__ == "__main__":
    unittest.main()
