import unittest

from neo_model_tag_join_text_u9025 import neo_model_tag_join_text_u9025


class TestNeoModelTagJoinTextU9025(unittest.TestCase):
    # 正常系: タグを「、」で結ぶ
    def test_normal_tags(self):
        self.assertEqual(neo_model_tag_join_text_u9025(["a", "b"]), "タグ: a、b")

    # 境界: 空の一覧は「タグ: なし」になる
    def test_empty_list(self):
        self.assertEqual(neo_model_tag_join_text_u9025([]), "タグ: なし")

    # 境界: 1 件だけなら区切りが付かない
    def test_single_tag(self):
        self.assertEqual(neo_model_tag_join_text_u9025(["x"]), "タグ: x")

    # 境界: 空文字の要素は ValueError になる
    def test_empty_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_model_tag_join_text_u9025(["a", ""])

    # 型エラー: list 以外、または要素が str 以外なら TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_tag_join_text_u9025("a")
        with self.assertRaises(TypeError):
            neo_model_tag_join_text_u9025([None])


if __name__ == "__main__":
    unittest.main()
