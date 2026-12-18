import unittest

from neo_token_mask_text import neo_token_mask_text


# 正常系と異常系を分けて確認する試験
class TestNeoTokenMaskText(unittest.TestCase):
    # 8 文字なら先頭 4 文字が伏せ字になる
    def test_masks_prefix_keeps_last_four(self):
        self.assertEqual(neo_token_mask_text("abcdefgh"), "****efgh")

    # 5 文字なら先頭 1 文字だけ伏せる
    def test_five_chars(self):
        self.assertEqual(neo_token_mask_text("abcde"), "*bcde")

    # 4 文字ちょうどは全部伏せる
    def test_four_chars_all_masked(self):
        self.assertEqual(neo_token_mask_text("abcd"), "****")

    # 1 文字でも全部伏せる
    def test_one_char(self):
        self.assertEqual(neo_token_mask_text("a"), "*")

    # 長い文字列でも末尾 4 文字だけが残る
    def test_long_token(self):
        self.assertEqual(neo_token_mask_text("sk-abcdefgh1234"), "***********1234")

    # 出力の長さは入力と同じ
    def test_length_preserved(self):
        token = "1234567890"
        self.assertEqual(len(neo_token_mask_text(token)), len(token))

    # 日本語の文字も 1 文字として扱う
    def test_multibyte_chars(self):
        self.assertEqual(neo_token_mask_text("あいうえおかきく"), "****おかきく")

    # 同じ入力には同じ結果を返す
    def test_deterministic(self):
        self.assertEqual(neo_token_mask_text("wxyz9999"), neo_token_mask_text("wxyz9999"))


class TestNeoTokenMaskTextErrors(unittest.TestCase):
    # None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(None)

    # 整数は TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(123)

    # bytes は str ではないので TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(b"abcdef")

    # list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(["abcd"])

    # bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(True)

    # float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text(1.5)

    # dict は TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_mask_text({"token": "abcd"})

    # 空文字は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_token_mask_text("")


if __name__ == "__main__":
    unittest.main()
