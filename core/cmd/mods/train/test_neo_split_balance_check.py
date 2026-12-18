import unittest

from neo_split_balance_check import neo_split_balance_check


class NeoSplitBalanceCheckTest(unittest.TestCase):
    # 正常系: 比が 3 以下なら ok になることを確認する

    def test_ok_when_ratio_is_within_three(self):
        self.assertEqual(neo_split_balance_check([10, 30]), {"ok": True, "problems": []})

    def test_ok_when_all_equal(self):
        self.assertEqual(neo_split_balance_check([5, 5, 5]), {"ok": True, "problems": []})

    # 境界・拒否系: 比が 3 を超えたら偏りとし、範囲外と型違いを拒否する

    def test_ratio_just_over_three_is_problem(self):
        self.assertEqual(
            neo_split_balance_check([10, 31]),
            {"ok": False, "problems": ["偏りが大きい"]},
        )

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            neo_split_balance_check([])

    def test_rejects_count_below_one(self):
        with self.assertRaises(ValueError):
            neo_split_balance_check([0, 5])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_split_balance_check([True, 2])
        with self.assertRaises(TypeError):
            neo_split_balance_check([1.0, 2])
        with self.assertRaises(TypeError):
            neo_split_balance_check((1, 2))


if __name__ == "__main__":
    unittest.main()
