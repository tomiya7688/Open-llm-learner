# check_lang_code（R15）の試験。正しい形、誤った形、型の誤りを確かめる。標準ライブラリの unittest だけを使う。

import unittest

from lang_code_check import check_lang_code


# {"責務":{"TestCheckLangCode":"言語コードの検査の正しい値・誤った値・型の誤りを試験する"},
#  "処理":["正しい形の値が True になることを確かめる","誤った形の値が False になることを確かめる","str 以外が TypeError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"AssertionError":"期待と異なる結果の時"}}
class TestCheckLangCode(unittest.TestCase):

    # 正しい形の値が True になることを確かめる
    def test_valid_codes(self):
        # 2 文字・3 文字の言語、任意の部分あり・なしを含める
        for code in ["ja", "en", "fil", "en-US", "zh-Hant", "de-1901", "ab-ABCDEFGH"]:
            with self.subTest(code=code):
                self.assertTrue(check_lang_code(code))

    # 誤った形の値が False になることを確かめる
    def test_invalid_codes(self):
        # 空、1 文字、4 文字以上、大文字の言語、区切りの誤り、部分の長さの誤り、部分が 2 つ以上、末尾の改行を含める
        for code in ["", "j", "abcd", "JA", "Ja", "ja_US", "ja-", "ja-U", "ja-ABCDEFGHI",
                     "ja-US-", "sr-Latn-RS", "123", "ja US", "ja\n", " ja", "en-US\n"]:
            with self.subTest(code=code):
                self.assertFalse(check_lang_code(code))

    # str 以外が TypeError になることを確かめる
    def test_non_str_raises_type_error(self):
        # None、数値、バイト列、リストは型の誤りとして TypeError にする
        for value in [None, 1, b"ja", ["ja"]]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_lang_code(value)


if __name__ == "__main__":
    unittest.main()
