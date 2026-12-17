import unittest

from code_token_split import code_token_split


class TestCodeTokenSplit(unittest.TestCase):
    # 正常な例: 識別子・記号・数値・空白の種類と並びを確かめる
    def test_normal(self):
        result = code_token_split("x = foo(1.5)")
        self.assertIsInstance(result, dict)
        self.assertEqual(
            result["tokens"],
            [
                {"type": "identifier", "text": "x"},
                {"type": "space", "text": " "},
                {"type": "symbol", "text": "="},
                {"type": "space", "text": " "},
                {"type": "identifier", "text": "foo"},
                {"type": "symbol", "text": "("},
                {"type": "number", "text": "1.5"},
                {"type": "symbol", "text": ")"},
            ],
        )

    # 壊れた例: 記号として扱えない文字や全角の空白でも例外にならず、記号・空白になる
    def test_broken(self):
        result = code_token_split("@#\u3000\x00")
        self.assertEqual(
            result["tokens"],
            [
                {"type": "symbol", "text": "@"},
                {"type": "symbol", "text": "#"},
                {"type": "space", "text": "\u3000"},
                {"type": "symbol", "text": "\x00"},
            ],
        )

    # 空の入力: トークンが空の辞書を返す
    def test_empty(self):
        self.assertEqual(code_token_split(""), {"tokens": []})

    # 型の検査: 文字列以外は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            code_token_split(None)


if __name__ == "__main__":
    unittest.main()
