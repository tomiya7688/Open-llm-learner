import unittest

from neo_page_index_check import neo_page_index_check


class NeoPageIndexCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界値を確認する

    def test_first_page_in_range(self):
        self.assertEqual(neo_page_index_check(1, 5), {"ok": True, "problems": []})

    def test_last_page_in_range(self):
        self.assertTrue(neo_page_index_check(5, 5)["ok"])

    def test_middle_page_in_range(self):
        self.assertTrue(neo_page_index_check(3, 5)["ok"])

    def test_single_page_total(self):
        self.assertTrue(neo_page_index_check(1, 1)["ok"])

    def test_large_values_in_range(self):
        self.assertTrue(neo_page_index_check(999, 1000)["ok"])

    def test_result_problems_empty_when_ok(self):
        self.assertEqual(neo_page_index_check(2, 2)["problems"], [])

    # 異常系: 範囲外と型違いを確認する

    def test_zero_index_is_rejected(self):
        self.assertEqual(
            neo_page_index_check(0, 5),
            {"ok": False, "problems": ["ページ番号が範囲外"]},
        )

    def test_negative_index_is_rejected(self):
        self.assertFalse(neo_page_index_check(-1, 5)["ok"])

    def test_index_over_total_is_rejected(self):
        self.assertFalse(neo_page_index_check(6, 5)["ok"])

    def test_zero_total_is_rejected(self):
        self.assertFalse(neo_page_index_check(1, 0)["ok"])

    def test_negative_total_is_rejected(self):
        self.assertFalse(neo_page_index_check(1, -3)["ok"])

    def test_float_index_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_index_check(1.0, 5)

    def test_str_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_index_check(1, "5")

    def test_bool_index_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_index_check(True, 5)

    def test_bool_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_page_index_check(1, True)

    def test_index_two_of_three(self):
        self.assertTrue(neo_page_index_check(2, 3)["ok"])

    def test_index_four_of_ten(self):
        self.assertTrue(neo_page_index_check(4, 10)["ok"])


if __name__ == "__main__":
    unittest.main()
