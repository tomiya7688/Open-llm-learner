import unittest

from neo_nonempty_str_check import nonempty_str_check


class NonemptyStrCheckTest(unittest.TestCase):
    # 正常系: 中身のある文字列が ok になることを確認する

    def test_plain_text_is_ok(self):
        self.assertEqual(nonempty_str_check("abc"), {"ok": True, "problems": []})

    def test_surrounding_spaces_do_not_make_it_empty(self):
        self.assertTrue(nonempty_str_check("  abc  ")["ok"])

    # 境界値: 200 文字の上限ちょうどと、その一文字超えを確認する

    def test_exactly_200_chars_is_ok(self):
        self.assertTrue(nonempty_str_check("a" * 200)["ok"])

    def test_201_chars_is_a_problem(self):
        result = nonempty_str_check("a" * 201)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 空と空白だけの文字列を問題にすることを確認する

    def test_empty_string_is_a_problem(self):
        result = nonempty_str_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_whitespace_only_is_a_problem(self):
        self.assertFalse(nonempty_str_check(" \t\n 　")["ok"])

    def test_spaces_only_and_too_long_gives_two_problems(self):
        # 空白だけで 201 文字なら、空と上限超えの両方を報告する
        result = nonempty_str_check(" " * 201)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        for value in [None, 1, b"abc", ["abc"]]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    nonempty_str_check(value)


if __name__ == "__main__":
    unittest.main()
