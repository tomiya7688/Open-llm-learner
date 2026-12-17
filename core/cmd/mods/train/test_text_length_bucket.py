# text_length_bucket の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"区分の境界、文字数、不正な入力の拒否を試験する"}}
import unittest

from text_length_bucket import text_length_bucket


class TextLengthBucketTest(unittest.TestCase):
    # {"責務":{"TextLengthBucketTest":"text_length_bucket の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 短い文字列は short
    def test_short_text(self):
        self.assertEqual(text_length_bucket("abc"), {"bucket": "short", "chars": 3})

    # 正常な例: 境界の 100 文字は medium、999 文字も medium
    def test_boundaries_for_medium(self):
        self.assertEqual(text_length_bucket("a" * 100)["bucket"], "medium")
        self.assertEqual(text_length_bucket("a" * 999)["bucket"], "medium")

    # 正常な例: 1000 文字以上は long
    def test_long_text(self):
        result = text_length_bucket("a" * 1000)
        self.assertEqual(result, {"bucket": "long", "chars": 1000})

    # 壊れた例: 文字列でなければ TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_length_bucket(None)

    # 空の入力: 空の文字列は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            text_length_bucket("")


if __name__ == "__main__":
    unittest.main()
