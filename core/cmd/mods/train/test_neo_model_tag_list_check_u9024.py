import unittest

from neo_model_tag_list_check_u9024 import neo_model_tag_list_check_u9024


class TestNeoModelTagListCheckU9024(unittest.TestCase):
    # 正常系: 件数が少なく空文字がなければ ok になる
    def test_normal_tags_are_ok(self):
        self.assertEqual(
            neo_model_tag_list_check_u9024(["a", "b"]),
            {"ok": True, "problems": []},
        )

    # 境界: 空の一覧と 10 件ちょうどは ok になる
    def test_count_boundary(self):
        self.assertEqual(neo_model_tag_list_check_u9024([]), {"ok": True, "problems": []})
        self.assertTrue(neo_model_tag_list_check_u9024([str(i) for i in range(10)])["ok"])

    # 境界: 11 件は件数超過として problems に入る
    def test_eleven_tags_is_problem(self):
        result = neo_model_tag_list_check_u9024([str(i) for i in range(11)])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["タグが 10 件を超える"])

    # 境界: 空文字の要素は problems に入る
    def test_empty_tag_is_problem(self):
        result = neo_model_tag_list_check_u9024(["a", ""])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["空のタグがある"])

    # 型エラー: list 以外、または要素が str 以外なら TypeError になる
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_tag_list_check_u9024("a")
        with self.assertRaises(TypeError):
            neo_model_tag_list_check_u9024(["a", 1])


if __name__ == "__main__":
    unittest.main()
