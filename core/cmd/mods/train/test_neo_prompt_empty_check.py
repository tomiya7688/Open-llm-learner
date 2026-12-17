import unittest

from neo_prompt_empty_check import EMPTY_MESSAGE, check_prompt_text


class CheckPromptTextTest(unittest.TestCase):
    # 正常系: 前後の空白を除いた本文が返ることを確認する

    def test_strips_leading_and_trailing_whitespace(self):
        result = check_prompt_text("  こんにちは \n")
        self.assertEqual(result, {"ok": True, "problems": [], "text": "こんにちは"})

    def test_keeps_inner_spaces(self):
        self.assertEqual(check_prompt_text(" a  b ")["text"], "a  b")

    # 境界値: 空に見える入力は、空文字と同じく ok False になることを確認する

    def test_empty_string_is_reported(self):
        result = check_prompt_text("")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], [EMPTY_MESSAGE])
        self.assertEqual(result["text"], "")

    def test_whitespace_only_is_reported(self):
        for value in ("  \n\t ", "\u3000\u3000"):
            with self.subTest(value=value):
                result = check_prompt_text(value)
                self.assertFalse(result["ok"])
                self.assertEqual(result["text"], "")

    def test_single_character_is_accepted(self):
        result = check_prompt_text("a")
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    def test_message_text_is_fixed(self):
        self.assertEqual(EMPTY_MESSAGE, "入力が空です")

    # 型エラー: None・bytes・数値は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_text(None)

    def test_bytes_and_number_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_text(b"text")
        with self.assertRaises(TypeError):
            check_prompt_text(0)


if __name__ == "__main__":
    unittest.main()
