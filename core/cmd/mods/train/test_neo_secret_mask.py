# neo_secret_mask の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_secret_mask import mask


# {"責務":{"MaskTest":"mask の置き換えと不正・空の入力を確かめる"},
#  "処理":["hf_・sk-・Bearer の各パターンが *** に置き換わることを確かめる","短い値や別の文字は置き換わらないことを確かめる","空文字列と str 以外の入力が正しく扱われることを確かめる"]}
class MaskTest(unittest.TestCase):
    # 正常: hf_ で始まる英数字 8 文字以上が置き換わる
    def test_masks_hf_token(self):
        self.assertEqual(mask("key=hf_abcdEFGH12 end"), "key=*** end")

    # 正常: sk- で始まる英数字 8 文字以上が置き換わる
    def test_masks_sk_token(self):
        self.assertEqual(mask("sk-ABCDEFGH1234"), "***")

    # 正常: Bearer の後ろの空白以外の文字列が置き換わり、Bearer は残る
    def test_masks_bearer_value_and_keeps_prefix(self):
        self.assertEqual(mask("Authorization: Bearer abc.def-123 ok"),
                         "Authorization: Bearer *** ok")

    # 正常: 置き換える対象が無い文字列は同じ内容を返す
    def test_text_without_secrets_is_unchanged(self):
        text = "hello world, token list"
        self.assertEqual(mask(text), text)

    # 境界: 英数字が 7 文字以下の hf_ と sk- は置き換えない
    def test_short_token_is_not_masked(self):
        self.assertEqual(mask("hf_abcdefg sk-abcdefg"), "hf_abcdefg sk-abcdefg")

    # 境界: 大文字の HF_ と小文字の bearer は置き換えない
    def test_case_sensitive_prefixes(self):
        self.assertEqual(mask("HF_abcdefgh1234"), "HF_abcdefgh1234")
        self.assertEqual(mask("bearer abcdefgh"), "bearer abcdefgh")

    # 空: 空文字列は空文字列を返す
    def test_empty_string_returns_empty(self):
        self.assertEqual(mask(""), "")

    # 不正: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            mask(None)
        with self.assertRaises(TypeError):
            mask(b"hf_abcdefgh")
        with self.assertRaises(TypeError):
            mask(12345678)


if __name__ == "__main__":
    unittest.main()
