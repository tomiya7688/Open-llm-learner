import unittest

from neo_warning_join_text import warning_join_text


class WarningJoinTextTest(unittest.TestCase):
    # 正常系: 件数に応じた連結と接頭辞を確認する

    def test_joins_two_warnings_with_separator(self):
        self.assertEqual(warning_join_text(["A", "B"]), "警告: A ／ B")

    def test_single_warning_has_prefix_only(self):
        self.assertEqual(warning_join_text(["容量不足"]), "警告: 容量不足")

    def test_empty_list_returns_empty_string(self):
        self.assertEqual(warning_join_text([]), "")

    def test_order_is_kept(self):
        self.assertEqual(warning_join_text(["後", "先"]), "警告: 後 ／ 先")

    # 境界: 空文字の要素は落とさず、そのまま連結する

    def test_empty_string_item_is_kept(self):
        self.assertEqual(warning_join_text(["", "B"]), "警告:  ／ B")

    # 型エラー: list 以外と、要素の型違いを確認する

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            warning_join_text("A")
        with self.assertRaises(TypeError):
            warning_join_text(("A", "B"))

    def test_rejects_non_str_item(self):
        with self.assertRaises(TypeError):
            warning_join_text(["A", 1])
        with self.assertRaises(TypeError):
            warning_join_text(["A", None])

    def test_rejects_bool_item(self):
        with self.assertRaises(TypeError):
            warning_join_text([True])


if __name__ == "__main__":
    unittest.main()
