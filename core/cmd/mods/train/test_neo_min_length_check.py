import unittest

from neo_min_length_check import check_min_length


class CheckMinLengthTest(unittest.TestCase):
    # 正常系: 下限以上の判定と問題一覧を確認する

    def test_longer_than_minimum_is_ok(self):
        self.assertEqual(check_min_length("猫が好き", 3), {"ok": True, "problems": [], "length": 4})

    def test_short_text_reports_problem(self):
        result = check_min_length("猫", 3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["length"], 1)

    # 境界値: 下限ちょうどと空文字を確認する

    def test_exact_minimum_is_ok(self):
        self.assertTrue(check_min_length("abc", 3)["ok"])

    def test_one_below_minimum_is_ng(self):
        self.assertFalse(check_min_length("ab", 3)["ok"])

    def test_zero_minimum_accepts_empty(self):
        self.assertEqual(check_min_length("", 0), {"ok": True, "problems": [], "length": 0})

    def test_empty_with_positive_minimum_is_ng(self):
        result = check_min_length("", 1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["length"], 0)

    # 拒否系: 型違いと負の下限を確認する

    def test_rejects_non_str_text(self):
        with self.assertRaises(TypeError):
            check_min_length(None, 1)

    def test_rejects_bool_and_float_minimum(self):
        with self.assertRaises(TypeError):
            check_min_length("a", True)
        with self.assertRaises(TypeError):
            check_min_length("a", 1.0)

    def test_rejects_negative_minimum(self):
        with self.assertRaises(ValueError):
            check_min_length("a", -1)


if __name__ == "__main__":
    unittest.main()
