#!/usr/bin/env python3
# 郵便番号の整形の試験: 区切りの除去、数字七桁の整形、数字七桁以外の例外。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import postal_format  # noqa: E402


class PostalFormatTest(unittest.TestCase):
    # {"責務":{"PostalFormatTest":"郵便番号の整形の試験"},"処理":["区切りの有無にかかわらず 123-4567 の形になることを確かめる","数字七桁以外が例外になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_整形して返す(self):
        # {"責務":{"test_整形して返す":"ハイフンあり・なし・空白ありの入力が 123-4567 の形になることを確かめる"},"処理":["ハイフンなしを整形する","ハイフンありはそのまま同じ形になる","空白を含む入力を整形する"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(postal_format.format_postal("1234567"), "123-4567")
        self.assertEqual(postal_format.format_postal("123-4567"), "123-4567")
        self.assertEqual(postal_format.format_postal(" 123 4567 "), "123-4567")

    def test_数字七桁以外は例外にする(self):
        # {"責務":{"test_数字七桁以外は例外にする":"数字七桁でない入力と文字列でない入力が ValueError になることを確かめる"},"処理":["桁数の違う入力を試す","数字以外を含む入力を試す","全角数字を試す","文字列でない入力を試す"],"引数":[],"戻り値":[],"副作用":{}}
        for text in ["12345", "123-45678", "abc-defg", "１２３-４５６７", "", 1234567, None]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    postal_format.format_postal(text)


if __name__ == "__main__":
    unittest.main()
