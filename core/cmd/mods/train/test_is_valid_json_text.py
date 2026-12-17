import unittest

from is_valid_json_text import is_valid_json_text


class TestIsValidJsonText(unittest.TestCase):
    # 正常な例: 読める JSON は valid と判定名 valid を返す
    def test_normal(self):
        result = is_valid_json_text('{"a": [1, true, null]}')
        self.assertIsInstance(result, dict)
        self.assertTrue(result["valid"])
        self.assertEqual(result["verdict"], "valid")
        self.assertEqual(result["message"], "JSON として読めます")

    # 壊れた例: 構文の誤りは syntax_error と行・列の文言、NaN は nonstandard_constant
    def test_broken(self):
        result = is_valid_json_text('{"a": 1,}')
        self.assertFalse(result["valid"])
        self.assertEqual(result["verdict"], "syntax_error")
        # 末尾のカンマの位置（1行8列）を文言に入れる
        self.assertEqual(result["message"], "1行8列付近で JSON として読めません")

        nan_result = is_valid_json_text('{"a": NaN}')
        self.assertFalse(nan_result["valid"])
        self.assertEqual(nan_result["verdict"], "nonstandard_constant")
        self.assertEqual(nan_result["message"], "標準外の値（NaN や Infinity）は使えません")

    # 空の入力: 空白だけも empty として valid を偽にする
    def test_empty(self):
        for text in ("", "   \n"):
            result = is_valid_json_text(text)
            self.assertFalse(result["valid"])
            self.assertEqual(result["verdict"], "empty")
            self.assertEqual(result["message"], "入力が空です")

    # 型の検査: 文字列以外は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            is_valid_json_text(123)


if __name__ == "__main__":
    unittest.main()
