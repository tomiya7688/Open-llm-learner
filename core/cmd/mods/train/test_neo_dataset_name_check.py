import unittest

from neo_dataset_name_check import neo_dataset_name_check


class NeoDatasetNameCheckTest(unittest.TestCase):
    # 正常系: 使える名前の例を確認する

    def test_simple_name_is_ok(self):
        self.assertEqual(neo_dataset_name_check("corpus"), {"ok": True, "problems": []})

    def test_hyphen_underscore_dot_is_ok(self):
        self.assertTrue(neo_dataset_name_check("ja-corpus_v1.2")["ok"])

    def test_digits_only_is_ok(self):
        self.assertTrue(neo_dataset_name_check("2026")["ok"])

    def test_one_char_name_is_ok(self):
        self.assertTrue(neo_dataset_name_check("a")["ok"])

    def test_sixty_four_char_name_is_ok(self):
        self.assertTrue(neo_dataset_name_check("a" * 64)["ok"])

    def test_uppercase_is_ok(self):
        self.assertTrue(neo_dataset_name_check("NewsData")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_dataset_name_check("corpus")["problems"], [])

    def test_failure_message_is_fixed(self):
        self.assertEqual(neo_dataset_name_check("")["problems"], ["名前が不正"])

    # 拒否系: 長さ・使えない文字・型違いを確認する

    def test_empty_name_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("")["ok"])

    def test_sixty_five_char_name_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("a" * 65)["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("my data")["ok"])

    def test_slash_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("a/b")["ok"])

    def test_japanese_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("データ")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(neo_dataset_name_check("corpus\n")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_name_check(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_name_check(True)


if __name__ == "__main__":
    unittest.main()
