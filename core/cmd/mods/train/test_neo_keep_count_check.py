import unittest

from neo_keep_count_check import keep_count_check


class KeepCountCheckTest(unittest.TestCase):
    # 正常系: 範囲内の保持数が ok になることを確認する

    def test_value_in_range_is_ok(self):
        self.assertEqual(keep_count_check(7), {"ok": True, "problems": []})

    # 境界値: 下限 1 と上限 100 は有効とする

    def test_lower_boundary(self):
        self.assertTrue(keep_count_check(1)["ok"])
        self.assertFalse(keep_count_check(0)["ok"])

    def test_upper_boundary(self):
        self.assertTrue(keep_count_check(100)["ok"])
        self.assertFalse(keep_count_check(101)["ok"])

    # 問題の検出: 範囲外は problems に一つ入ることを確認する

    def test_zero_gives_one_problem(self):
        result = keep_count_check(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_gives_problem(self):
        self.assertFalse(keep_count_check(-5)["ok"])

    def test_problem_message_names_the_range(self):
        message = keep_count_check(500)["problems"][0]
        self.assertIn("100", message)

    # 型エラー: bool・float・str・None を拒否することを確認する

    def test_rejects_bool_even_though_it_equals_one(self):
        with self.assertRaises(TypeError):
            keep_count_check(True)

    def test_rejects_float_str_and_none(self):
        with self.assertRaises(TypeError):
            keep_count_check(2.0)
        with self.assertRaises(TypeError):
            keep_count_check("3")
        with self.assertRaises(TypeError):
            keep_count_check(None)


if __name__ == "__main__":
    unittest.main()
