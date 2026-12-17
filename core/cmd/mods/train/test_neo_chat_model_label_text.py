import unittest

from neo_chat_model_label_text import chat_model_label_text


class ChatModelLabelTextTest(unittest.TestCase):
    # 正常系: 「名前 (系統)」の形になることを確認する

    def test_basic_label(self):
        self.assertEqual(chat_model_label_text("llama-3", "transformer"), "llama-3 (transformer)")

    def test_other_family(self):
        self.assertEqual(chat_model_label_text("tiny-rnn", "rnn"), "tiny-rnn (rnn)")

    def test_japanese_name(self):
        self.assertEqual(chat_model_label_text("日本語モデル", "transformer"), "日本語モデル (transformer)")

    def test_outer_spaces_are_removed(self):
        self.assertEqual(chat_model_label_text("  gemma  ", " cnn "), "gemma (cnn)")

    def test_inner_space_kept(self):
        self.assertEqual(chat_model_label_text("my model", "mlp"), "my model (mlp)")

    def test_long_name(self):
        name = "m" * 100
        self.assertEqual(chat_model_label_text(name, "x"), f"{name} (x)")

    def test_returns_str(self):
        self.assertIsInstance(chat_model_label_text("a", "b"), str)

    def test_name_with_digits_and_dots(self):
        self.assertEqual(chat_model_label_text("v1.2", "t"), "v1.2 (t)")

    # 拒否系: 空と型違いを確認する

    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_model_label_text("", "transformer")

    def test_whitespace_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_model_label_text("   ", "transformer")

    def test_empty_family_raises_value_error(self):
        with self.assertRaises(ValueError):
            chat_model_label_text("llama", "")

    def test_bool_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_model_label_text(True, "transformer")

    def test_int_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_model_label_text(3, "transformer")

    def test_none_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_model_label_text(None, "transformer")

    def test_int_family_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_model_label_text("llama", 1)

    def test_bool_family_raises_type_error(self):
        with self.assertRaises(TypeError):
            chat_model_label_text("llama", False)


if __name__ == "__main__":
    unittest.main()
