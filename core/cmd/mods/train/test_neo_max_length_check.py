import unittest

from neo_max_length_check import check_max_length


class CheckMaxLengthTest(unittest.TestCase):
    # 正常系: 上限以下の判定と問題一覧を確認する

    def test_shorter_than_maximum_is_ok(self):
        self.assertEqual(check_max_length("猫", 3), {"ok": True, "problems": [], "length": 1})

    def test_too_long_text_reports_problem(self):
        result = check_max_length("abcd", 3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["length"], 4)

    # 境界値: 上限ちょうどと上限 1 を確認する

    def test_exact_maximum_is_ok(self):
        self.assertTrue(check_max_length("abc", 3)["ok"])

    def test_one_over_maximum_is_ng(self):
        self.assertFalse(check_max_length("abcd", 3)["ok"])

    def test_minimum_maximum_one(self):
        self.assertTrue(check_max_length("a", 1)["ok"])
        self.assertFalse(check_max_length("ab", 1)["ok"])

    def test_empty_text_is_ok(self):
        self.assertEqual(check_max_length("", 1), {"ok": True, "problems": [], "length": 0})

    # 拒否系: 型違いと上限 0 以下を確認する

    def test_rejects_non_str_text(self):
        with self.assertRaises(TypeError):
            check_max_length(b"a", 1)

    def test_rejects_bool_and_float_maximum(self):
        with self.assertRaises(TypeError):
            check_max_length("a", True)
        with self.assertRaises(TypeError):
            check_max_length("a", 2.0)

    def test_rejects_zero_or_negative_maximum(self):
        with self.assertRaises(ValueError):
            check_max_length("a", 0)
        with self.assertRaises(ValueError):
            check_max_length("a", -5)


if __name__ == "__main__":
    unittest.main()
