import unittest

from neo_chat_code_lang_label import neo_chat_code_lang_label


class TestNeoChatCodeLangLabel(unittest.TestCase):
    def test_lowercases(self):
        self.assertEqual(neo_chat_code_lang_label("Python"), "python")
        self.assertEqual(neo_chat_code_lang_label("C++"), "c++")

    def test_empty_is_unknown(self):
        self.assertEqual(neo_chat_code_lang_label(""), "不明")
        self.assertEqual(neo_chat_code_lang_label("   "), "不明")

    def test_length_boundary(self):
        self.assertEqual(neo_chat_code_lang_label("a" * 16), "a" * 16)
        with self.assertRaises(ValueError):
            neo_chat_code_lang_label("a" * 17)

    def test_non_ascii_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_code_lang_label("パイソン")
        with self.assertRaises(ValueError):
            neo_chat_code_lang_label("py thon")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_code_lang_label(None)
        with self.assertRaises(TypeError):
            neo_chat_code_lang_label(3)


if __name__ == "__main__":
    unittest.main()
