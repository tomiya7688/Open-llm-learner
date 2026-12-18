import unittest

from neo_eval_set_name_check import eval_set_name_check


class EvalSetNameCheckTest(unittest.TestCase):
    # 正常系: 命名規則に合う名前を ok にする

    def test_accepts_lowercase_letters(self):
        self.assertTrue(eval_set_name_check("abc")["ok"])

    def test_accepts_digits(self):
        self.assertTrue(eval_set_name_check("123")["ok"])

    def test_accepts_underscore_and_hyphen(self):
        self.assertTrue(eval_set_name_check("eval_set-1")["ok"])

    def test_accepts_single_character(self):
        self.assertTrue(eval_set_name_check("a")["ok"])

    def test_accepts_exactly_40_characters(self):
        self.assertTrue(eval_set_name_check("a" * 40)["ok"])

    def test_accepts_mixed_name(self):
        self.assertTrue(eval_set_name_check("ja-qa_v2")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(eval_set_name_check("set1"), {"ok": True, "problems": []})

    def test_result_is_dict_with_ok_and_problems(self):
        result = eval_set_name_check("set1")
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 異常系: 規則外の名前は ng にし、問題を一覧に入れる、型違いは TypeError

    def test_rejects_41_characters(self):
        result = eval_set_name_check("a" * 41)
        self.assertFalse(result["ok"])

    def test_rejects_empty_string(self):
        self.assertFalse(eval_set_name_check("")["ok"])

    def test_rejects_uppercase(self):
        self.assertFalse(eval_set_name_check("Abc")["ok"])

    def test_rejects_space(self):
        self.assertFalse(eval_set_name_check("a b")["ok"])

    def test_rejects_trailing_newline(self):
        self.assertFalse(eval_set_name_check("abc\n")["ok"])

    def test_rejects_non_ascii(self):
        self.assertFalse(eval_set_name_check("評価")["ok"])

    def test_rejects_slash(self):
        self.assertFalse(eval_set_name_check("../x")["ok"])

    def test_ng_result_has_problem_message(self):
        result = eval_set_name_check("NG")
        self.assertTrue(len(result["problems"]) >= 1)

    def test_rejects_none_with_type_error(self):
        with self.assertRaises(TypeError):
            eval_set_name_check(None)

    def test_rejects_bytes_with_type_error(self):
        with self.assertRaises(TypeError):
            eval_set_name_check(b"abc")


if __name__ == "__main__":
    unittest.main()
