import unittest

from neo_list_count_check import list_count_check


class ListCountCheckTest(unittest.TestCase):
    # 正常系: 範囲内の件数が ok になり、「N 件」の形で示されることを確認する

    def test_three_items_is_ok(self):
        self.assertEqual(
            list_count_check(["a", "b", "c"]),
            {"ok": True, "problems": [], "count_text": "3 件"},
        )

    def test_contents_do_not_matter(self):
        self.assertEqual(list_count_check([None, 1, {}])["count_text"], "3 件")

    # 境界値: 1 件と 100 件は有効、0 件と 101 件は範囲外にする

    def test_lower_boundary_one_is_ok(self):
        self.assertTrue(list_count_check([0])["ok"])

    def test_upper_boundary_100_is_ok(self):
        self.assertTrue(list_count_check([0] * 100)["ok"])

    def test_empty_list_is_out_of_range(self):
        result = list_count_check([])
        self.assertFalse(result["ok"])
        self.assertEqual(result["count_text"], "0 件")
        self.assertEqual(len(result["problems"]), 1)

    def test_101_items_is_out_of_range(self):
        result = list_count_check([0] * 101)
        self.assertFalse(result["ok"])
        self.assertEqual(result["count_text"], "101 件")
        self.assertIn("実際は 101 件", result["problems"][0])

    # 型エラー: list 以外（tuple や文字列を含む）を拒否することを確認する

    def test_rejects_non_list(self):
        for value in [(1, 2), "abc", None, {"a": 1}]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    list_count_check(value)


if __name__ == "__main__":
    unittest.main()
