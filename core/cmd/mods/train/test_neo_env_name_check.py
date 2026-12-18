import unittest

from neo_env_name_check import env_name_check


class EnvNameCheckTest(unittest.TestCase):
    # 正常系: 形式に合う環境変数名は True になることを確認する

    def test_simple_name_is_ok(self):
        self.assertTrue(env_name_check("HOME"))

    def test_single_letter_is_ok(self):
        self.assertTrue(env_name_check("A"))

    def test_underscore_inside_is_ok(self):
        self.assertTrue(env_name_check("MY_VAR_1"))

    def test_digits_after_first_are_ok(self):
        self.assertTrue(env_name_check("A1B2"))

    def test_underscore_after_first_is_ok(self):
        self.assertTrue(env_name_check("A_"))

    def test_long_name_is_ok(self):
        self.assertTrue(env_name_check("NEO_TRAIN_CHECKPOINT_DIR_2"))

    def test_trailing_underscore_is_ok(self):
        self.assertTrue(env_name_check("LOG_"))

    def test_all_caps_word_is_ok(self):
        self.assertTrue(env_name_check("PATH"))

    # 異常系: 形式に合わない名前は False、型違いは TypeError を確認する

    def test_lowercase_is_not_ok(self):
        self.assertFalse(env_name_check("home"))

    def test_mixed_case_is_not_ok(self):
        self.assertFalse(env_name_check("Home"))

    def test_leading_digit_is_not_ok(self):
        self.assertFalse(env_name_check("1A"))

    def test_leading_underscore_is_not_ok(self):
        self.assertFalse(env_name_check("_A"))

    def test_empty_is_not_ok(self):
        self.assertFalse(env_name_check(""))

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(env_name_check("A\n"))

    def test_hyphen_is_not_ok(self):
        self.assertFalse(env_name_check("A-B"))

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            env_name_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            env_name_check(10)


if __name__ == "__main__":
    unittest.main()
