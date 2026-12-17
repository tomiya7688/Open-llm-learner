import unittest

from json_canonical_text import json_canonical_text


class TestJsonCanonicalText(unittest.TestCase):
    # 正常な例: キーを並べ替え、区切りを詰め、非ASCII文字をそのまま出す
    def test_normal(self):
        result = json_canonical_text({"b": 1, "a": {"d": [True, "日本語"], "c": None}})
        self.assertIsInstance(result, dict)
        self.assertEqual(result["text"], '{"a":{"c":null,"d":[true,"日本語"]},"b":1}')

    # 壊れた例: NaN は ValueError、JSON にできない型は TypeError
    def test_broken(self):
        with self.assertRaises(ValueError):
            json_canonical_text({"a": float("nan")})
        with self.assertRaises(TypeError):
            json_canonical_text({"a": object()})

    # 空の入力: None・空の辞書・空の文字列をそれぞれ JSON の表記にする
    def test_empty(self):
        self.assertEqual(json_canonical_text(None), {"text": "null"})
        self.assertEqual(json_canonical_text({}), {"text": "{}"})
        self.assertEqual(json_canonical_text(""), {"text": '""'})


if __name__ == "__main__":
    unittest.main()
