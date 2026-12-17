import unittest

from neo_list_join_text import join_list_text


class ListJoinTextTest(unittest.TestCase):
    # 正常系: 2 件と 3 件以上の連結を確認する

    def test_two_items_use_to(self):
        self.assertEqual(join_list_text(["A", "B"]), "A と B")

    def test_three_or_more_items_use_comma_then_to(self):
        self.assertEqual(join_list_text(["A", "B", "C"]), "A、B と C")
        self.assertEqual(join_list_text(["A", "B", "C", "D"]), "A、B、C と D")

    # 境界値: 0 件と 1 件の扱いを確認する

    def test_empty_list_gives_empty_string(self):
        self.assertEqual(join_list_text([]), "")

    def test_single_item_is_returned_as_is(self):
        self.assertEqual(join_list_text(["A"]), "A")

    def test_empty_string_item_is_kept(self):
        self.assertEqual(join_list_text(["", "B"]), " と B")

    # 型エラー: list 以外と要素の型違いを確認する

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            join_list_text(("A", "B"))
        with self.assertRaises(TypeError):
            join_list_text("AB")

    def test_rejects_non_str_item(self):
        with self.assertRaises(TypeError):
            join_list_text(["A", 2])
        with self.assertRaises(TypeError):
            join_list_text(["A", None])


if __name__ == "__main__":
    unittest.main()
