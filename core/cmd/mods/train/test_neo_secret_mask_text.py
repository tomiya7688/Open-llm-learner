"""neo_secret_mask_text の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_secret_mask_text import mask_secret


class TestMaskSecret(unittest.TestCase):
    # 正常系: 5 文字以上は先頭 4 文字を残す
    def test_long_secret_keeps_four(self):
        self.assertEqual(mask_secret("abcdefgh"), "abcd****")

    # 正常系: ちょうど 5 文字は先頭 4 文字を残す
    def test_five_chars_keeps_four(self):
        self.assertEqual(mask_secret("abcde"), "abcd****")

    # 正常系: ちょうど 4 文字は全て伏せる
    def test_four_chars_fully_masked(self):
        self.assertEqual(mask_secret("abcd"), "****")

    # 正常系: 1 文字も全て伏せる
    def test_one_char_fully_masked(self):
        self.assertEqual(mask_secret("a"), "****")

    # 正常系: 3 文字も全て伏せる
    def test_three_chars_fully_masked(self):
        self.assertEqual(mask_secret("xyz"), "****")

    # 正常系: 日本語の文字も文字単位で数えること
    def test_japanese_chars_counted_by_char(self):
        self.assertEqual(mask_secret("あいうえお"), "あいうえ****")

    # 正常系: 記号を含む秘密も先頭 4 文字だけ残すこと
    def test_symbols_are_masked(self):
        self.assertEqual(mask_secret("sk-live-123"), "sk-l****")

    # 正常系: 長い秘密でも結果は 8 文字であること
    def test_result_length_is_eight_for_long(self):
        self.assertEqual(len(mask_secret("x" * 50)), 8)

    # 拒否系: 空文字列は ValueError
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            mask_secret("")

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(True)

    # 拒否系: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(None)

    # 拒否系: int は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(12345)

    # 拒否系: bytes は TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(b"abcdef")

    # 拒否系: list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(["abcdef"])

    # 拒否系: dict は TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret({"k": "v"})

    # 拒否系: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask_secret(1.5)


if __name__ == "__main__":
    unittest.main()
