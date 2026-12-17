import unittest

from neo_token_hidden_text import neo_token_hidden_text


class NeoTokenHiddenTextTest(unittest.TestCase):
    # 正常系: 設定済みと未設定の表示を確認する

    def test_set_label(self):
        self.assertEqual(neo_token_hidden_text("set"), "設定済み（****）")

    def test_unset_label(self):
        self.assertEqual(neo_token_hidden_text("unset"), "未設定")

    def test_set_output_is_masked(self):
        self.assertIn("****", neo_token_hidden_text("set"))

    def test_unset_output_has_no_mask(self):
        self.assertNotIn("*", neo_token_hidden_text("unset"))

    def test_returns_str(self):
        self.assertIsInstance(neo_token_hidden_text("set"), str)

    def test_two_states_differ(self):
        self.assertNotEqual(neo_token_hidden_text("set"), neo_token_hidden_text("unset"))

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_token_hidden_text("unset"), neo_token_hidden_text("unset"))

    def test_keyword_argument_works(self):
        self.assertEqual(neo_token_hidden_text(state="unset"), "未設定")

    # 拒否系: 未知の状態と型違いを確認する

    def test_uppercase_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_token_hidden_text("SET")

    def test_empty_string_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_token_hidden_text("")

    def test_unknown_word_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_token_hidden_text("none")

    def test_trailing_space_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_token_hidden_text("set ")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_hidden_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_hidden_text(1)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_hidden_text(True)

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_token_hidden_text(b"set")


if __name__ == "__main__":
    unittest.main()
