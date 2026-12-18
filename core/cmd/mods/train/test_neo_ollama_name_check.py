import unittest

from neo_ollama_name_check import ollama_name_check


class OllamaNameCheckTest(unittest.TestCase):
    # 正常系: 規則に合う名前が合格することを確認する

    def test_simple_name_is_ok(self):
        self.assertEqual(ollama_name_check("llama3"), {"ok": True, "problems": []})

    def test_name_with_dot_is_ok(self):
        self.assertTrue(ollama_name_check("qwen2.5")["ok"])

    def test_name_with_dash_is_ok(self):
        self.assertTrue(ollama_name_check("gemma-2b")["ok"])

    def test_name_with_underscore_is_ok(self):
        self.assertTrue(ollama_name_check("tiny_model")["ok"])

    def test_single_character_is_ok(self):
        self.assertTrue(ollama_name_check("a")["ok"])

    def test_digit_start_is_ok(self):
        self.assertTrue(ollama_name_check("7b-chat")["ok"])

    def test_64_characters_is_ok(self):
        self.assertTrue(ollama_name_check("a" * 64)["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(ollama_name_check("phi3")["problems"], [])

    # 異常系: 規則外の名前と型違いを確認する

    def test_uppercase_is_rejected(self):
        self.assertFalse(ollama_name_check("Llama3")["ok"])

    def test_empty_name_is_rejected(self):
        result = ollama_name_check("")
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    def test_leading_dot_is_rejected(self):
        self.assertFalse(ollama_name_check(".hidden")["ok"])

    def test_space_is_rejected(self):
        self.assertFalse(ollama_name_check("my model")["ok"])

    def test_trailing_newline_is_rejected(self):
        self.assertFalse(ollama_name_check("llama3\n")["ok"])

    def test_65_characters_is_rejected(self):
        result = ollama_name_check("a" * 65)
        self.assertFalse(result["ok"])
        self.assertIn("64 文字以下にしてください", result["problems"])

    def test_slash_is_rejected(self):
        self.assertFalse(ollama_name_check("owner/name")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            ollama_name_check(123)
        with self.assertRaises(TypeError):
            ollama_name_check(None)


if __name__ == "__main__":
    unittest.main()
