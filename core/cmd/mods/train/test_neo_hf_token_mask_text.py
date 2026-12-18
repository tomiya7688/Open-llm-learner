# 判断: 純粋関数。副作用なし。
# neo_hf_token_mask_text（U9121）の試験。トークンの値は画面に出さない。

import unittest

from neo_hf_token_mask_text import neo_hf_token_mask_text


class TestNeoHfTokenMaskText(unittest.TestCase):
    # 正常系: 末尾 4 字だけ残し、hf_ と伏字の形にする
    def test_masks_keeping_last_four(self):
        self.assertEqual(neo_hf_token_mask_text("hf_abcdefgh1234"), "hf_****1234")

    # 境界: 4 字以下は伏字だけを返し、末尾を出さない
    def test_short_token_returns_mask_only(self):
        self.assertEqual(neo_hf_token_mask_text("abcd"), "****")
        self.assertEqual(neo_hf_token_mask_text("a"), "****")

    # 境界: 5 字なら末尾 4 字が残る
    def test_five_chars_boundary(self):
        self.assertEqual(neo_hf_token_mask_text("abcde"), "hf_****bcde")

    # エラー: 空文字は ValueError
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_hf_token_mask_text("")

    # 型エラー: 文字列以外と bool は TypeError
    def test_type_errors(self):
        for bad in (None, 12345, b"hf_abcdefgh", True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    neo_hf_token_mask_text(bad)


if __name__ == "__main__":
    unittest.main()
