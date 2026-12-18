import unittest

from neo_model_id_text import model_id_text


class ModelIdTextTest(unittest.TestCase):
    # 正常系: 所有者名と名前から owner/name を作ることを確認する

    def test_simple_pair(self):
        self.assertEqual(model_id_text("tomiya", "tiny-llm"), "tomiya/tiny-llm")

    def test_dot_in_name_is_kept(self):
        self.assertEqual(model_id_text("org", "model.v2"), "org/model.v2")

    def test_underscore_in_owner_is_kept(self):
        self.assertEqual(model_id_text("my_org", "base"), "my_org/base")

    def test_digits_are_kept(self):
        self.assertEqual(model_id_text("user123", "7b"), "user123/7b")

    def test_single_character_parts(self):
        self.assertEqual(model_id_text("a", "b"), "a/b")

    def test_hyphen_only_part_is_allowed(self):
        self.assertEqual(model_id_text("-", "x"), "-/x")

    def test_result_has_exactly_one_slash(self):
        self.assertEqual(model_id_text("o", "n").count("/"), 1)

    def test_result_is_str(self):
        self.assertIsInstance(model_id_text("o", "n"), str)

    # 異常系: 空・スラッシュ・規則外の文字と型違いを確認する

    def test_empty_owner_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("", "name")

    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("owner", "")

    def test_slash_in_owner_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("a/b", "name")

    def test_slash_in_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("owner", "x/y")

    def test_space_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("my org", "name")

    def test_non_ascii_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("owner", "モデル")

    def test_trailing_newline_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_id_text("owner", "name\n")

    def test_non_str_owner_raises_type_error(self):
        with self.assertRaises(TypeError):
            model_id_text(1, "name")

    def test_non_str_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            model_id_text("owner", None)


if __name__ == "__main__":
    unittest.main()
