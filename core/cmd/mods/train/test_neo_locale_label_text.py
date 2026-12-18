import json
import unittest

from neo_locale_label_text import neo_locale_label_text


class TestNeoLocaleLabelText(unittest.TestCase):
    # 正常系

    def test_ok_ja_JPは日本語になる(self):
        self.assertEqual(neo_locale_label_text("ja-JP"), "日本語")

    def test_ok_en_USは英語米国になる(self):
        self.assertEqual(neo_locale_label_text("en-US"), "英語（米国）")

    def test_ok_結果は文字列になる(self):
        self.assertIsInstance(neo_locale_label_text("ja-JP"), str)

    def test_ok_同じ入力は同じ結果になる(self):
        self.assertEqual(neo_locale_label_text("en-US"), neo_locale_label_text("en-US"))

    def test_ok_二つの言語地域は別々の表示名になる(self):
        self.assertNotEqual(neo_locale_label_text("ja-JP"), neo_locale_label_text("en-US"))

    def test_ok_結果はjsonで表せる(self):
        label = neo_locale_label_text("ja-JP")
        self.assertEqual(json.loads(json.dumps(label)), label)

    def test_ok_表示名は空でない(self):
        self.assertTrue(neo_locale_label_text("en-US"))

    def test_ok_表示名に英語の地域名が含まれる(self):
        self.assertIn("米国", neo_locale_label_text("en-US"))

    # 異常系

    def test_err_未対応の言語地域は値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_locale_label_text("fr-FR")

    def test_err_小文字の地域指定は値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_locale_label_text("ja-jp")

    def test_err_空文字は値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_locale_label_text("")

    def test_err_アンダースコア区切りは値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_locale_label_text("ja_JP")

    def test_err_Noneは型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_locale_label_text(None)

    def test_err_整数は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_locale_label_text(1)

    def test_err_リストは型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_locale_label_text(["ja-JP"])

    def test_err_バイト列は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_locale_label_text(b"en-US")


if __name__ == "__main__":
    unittest.main()
