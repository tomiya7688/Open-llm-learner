"""check_output_name の試験。"""

import unittest

from output_name_check import check_output_name


class CheckOutputNameTest(unittest.TestCase):
    # 正常な保存名は None を返すことを確かめる。
    def test_valid_names_return_none(self):
        for name in ["model", "run-01_final", "学習結果", "a.b", "a" * 120, "x y"]:
            with self.subTest(name=name):
                self.assertIsNone(check_output_name(name))

    # 空の名前は問題として説明文を返すことを確かめる。
    def test_empty_name_is_problem(self):
        self.assertIsInstance(check_output_name(""), str)

    # 120 文字ちょうどは許可し、121 文字は問題になることを確かめる。
    def test_length_boundary(self):
        self.assertIsNone(check_output_name("a" * 120))
        self.assertIsInstance(check_output_name("a" * 121), str)

    # 禁止文字をそれぞれ含むと問題になることを確かめる。
    def test_forbidden_chars_are_problems(self):
        for ch in '/\\:*?"<>|':
            with self.subTest(ch=ch):
                self.assertIsInstance(check_output_name(f"a{ch}b"), str)

    # 先頭または末尾が . か空白だと問題になることを確かめる。
    def test_leading_trailing_dot_or_space_are_problems(self):
        for name in [".a", "a.", " a", "a ", "\ta", "a\n", " "]:
            with self.subTest(name=name):
                self.assertIsInstance(check_output_name(name), str)

    # 中間の . と空白は問題にならないことを確かめる。
    def test_inner_dot_and_space_are_allowed(self):
        self.assertIsNone(check_output_name("a.b c"))

    # str 以外は TypeError になることを確かめる。
    def test_non_str_raises_type_error(self):
        for value in [None, 1, b"abc", ["a"]]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_output_name(value)


if __name__ == "__main__":
    unittest.main()
