import unittest

from neo_plateau_check import plateau_check


class PlateauCheckTest(unittest.TestCase):
    # 正常系: 末尾 n 個の差で横ばいを判定することを確認する

    def test_flat_tail_is_plateau(self):
        result = plateau_check([0.9, 0.5, 0.30, 0.30, 0.30], 3, 0.0)
        self.assertEqual(result, {"plateau": True, "problems": []})

    def test_spread_above_eps_is_not_plateau(self):
        result = plateau_check([0.3, 0.2, 0.4], 3, 0.1)
        self.assertEqual(result, {"plateau": False, "problems": []})

    def test_int_values_are_accepted(self):
        self.assertTrue(plateau_check([1, 1, 1], 3, 0)["plateau"])

    # 境界値: 差がちょうど eps の時と、古い値を無視することを確認する

    def test_spread_equal_to_eps_is_plateau(self):
        self.assertTrue(plateau_check([0.1, 0.2], 2, 0.1)["plateau"])

    def test_only_last_n_values_are_used(self):
        self.assertTrue(plateau_check([0.1, 0.9, 0.5, 0.5], 2, 0.0)["plateau"])

    # 要素数不足: 判定せず理由を problems に入れることを確認する

    def test_short_list_gives_reason(self):
        result = plateau_check([0.5], 3, 0.1)
        self.assertFalse(result["plateau"])
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 窓幅・許容差・有限でない要素の範囲を確認する

    def test_n_below_two_raises_value_error(self):
        with self.assertRaises(ValueError):
            plateau_check([0.1, 0.1], 1, 0.0)
        with self.assertRaises(ValueError):
            plateau_check([0.1, 0.1], 0, 0.0)

    def test_negative_eps_raises_value_error(self):
        with self.assertRaises(ValueError):
            plateau_check([0.1, 0.1], 2, -0.1)

    def test_nonfinite_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            plateau_check([0.1, float("nan")], 2, 0.1)

    # 型違い: bool と数値以外、list 以外を確認する

    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            plateau_check("abc", 2, 0.1)
        with self.assertRaises(TypeError):
            plateau_check([0.1, "x"], 2, 0.1)
        with self.assertRaises(TypeError):
            plateau_check([0.1, 0.1], 2.0, 0.1)
        with self.assertRaises(TypeError):
            plateau_check([0.1, 0.1], True, 0.1)
        with self.assertRaises(TypeError):
            plateau_check([0.1, 0.1], 2, None)


if __name__ == "__main__":
    unittest.main()
