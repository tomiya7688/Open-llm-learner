import unittest

from neo_json_key_check import neo_json_key_check


class JsonKeyCheckTest(unittest.TestCase):
    # 正常系: 仕様に合うキーが合格することを確認する

    def test_valid_key_passes(self):
        self.assertEqual(
            neo_json_key_check("model_name"), {"ok": True, "problems": []}
        )

    def test_digits_and_underscore_after_first_letter_pass(self):
        self.assertTrue(neo_json_key_check("a_1")["ok"])

    def test_length_boundaries_pass(self):
        # 1 文字と 40 文字はどちらも有効な境界値
        self.assertTrue(neo_json_key_check("a")["ok"])
        self.assertTrue(neo_json_key_check("a" * 40)["ok"])

    # 拒否系: 各条件の違反が問題として返ることを確認する

    def test_empty_key_fails_with_one_problem(self):
        got = neo_json_key_check("")
        self.assertFalse(got["ok"])
        self.assertEqual(len(got["problems"]), 1)

    def test_too_long_key_fails(self):
        # 41 文字は長さの問題 1 件だけになる（他の条件は満たすため）
        got = neo_json_key_check("a" * 41)
        self.assertFalse(got["ok"])
        self.assertEqual(len(got["problems"]), 1)

    def test_digit_first_character_fails_with_one_problem(self):
        # 数字で始まる時は、先頭の問題 1 件だけになる
        got = neo_json_key_check("1a")
        self.assertFalse(got["ok"])
        self.assertEqual(len(got["problems"]), 1)

    def test_uppercase_first_character_fails(self):
        # 大文字は先頭の問題と文字種の問題の両方に当たるため、2 件になる
        got = neo_json_key_check("Key")
        self.assertFalse(got["ok"])
        self.assertEqual(len(got["problems"]), 2)

    def test_bad_inner_character_fails(self):
        for key in ["a-b", "a b", "a\n", "aé"]:
            with self.subTest(key=key):
                self.assertFalse(neo_json_key_check(key)["ok"])

    def test_non_ascii_first_letter_reports_two_problems(self):
        # 非 ASCII の先頭文字は先頭の問題と文字種の問題の両方になる
        got = neo_json_key_check("é")
        self.assertFalse(got["ok"])
        self.assertEqual(len(got["problems"]), 2)

    # 拒否系: 型違いを確認する

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_json_key_check(None)
        with self.assertRaises(TypeError):
            neo_json_key_check(["a"])


if __name__ == "__main__":
    unittest.main()
