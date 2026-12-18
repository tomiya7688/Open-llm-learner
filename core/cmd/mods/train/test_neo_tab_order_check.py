import unittest

from neo_tab_order_check import neo_tab_order_check


class NeoTabOrderCheckTest(unittest.TestCase):
    # 正常系: 重複のないタブ順を確認する

    def test_accepts_unique_order(self):
        self.assertEqual(neo_tab_order_check(["入力", "結果", "設定"]), {"ok": True, "problems": []})

    def test_accepts_single_tab(self):
        self.assertEqual(neo_tab_order_check(["入力"]), {"ok": True, "problems": []})

    # 問題検出: 重複を problems に載せることを確認する

    def test_reports_duplicates(self):
        self.assertEqual(
            neo_tab_order_check(["入力", "結果", "入力"]),
            {"ok": False, "problems": ["タブ順の重複"]},
        )

    # 拒否系: 空・型違いを確認する

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            neo_tab_order_check([])

    def test_rejects_non_list_and_non_string_items(self):
        with self.assertRaises(TypeError):
            neo_tab_order_check("入力")
        with self.assertRaises(TypeError):
            neo_tab_order_check(["入力", 1])


if __name__ == "__main__":
    unittest.main()
