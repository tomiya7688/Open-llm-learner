import unittest

from neo_path_join_check import path_join_check


class PathJoinCheckTest(unittest.TestCase):
    # 正常系: 問題がなければ「/」で結んだパスが返ることを確認する

    def test_joins_parts_with_slash(self):
        result = path_join_check(["data", "train", "a.txt"])
        self.assertEqual(result, {"ok": True, "problems": [], "path": "data/train/a.txt"})

    def test_single_part_is_returned_as_is(self):
        result = path_join_check(["model"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["path"], "model")

    # 境界値: 空のリストと部分一致の扱いを確認する

    def test_empty_list_is_not_ok(self):
        result = path_join_check([])
        self.assertFalse(result["ok"])
        self.assertEqual(result["path"], "")

    def test_empty_string_part_is_rejected(self):
        result = path_join_check(["a", "", "b"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["path"], "")

    def test_dotdot_inside_name_is_rejected(self):
        # 安全側に倒し、「a..b」のような名前も部分一致で拒否する
        result = path_join_check(["a..b"])
        self.assertFalse(result["ok"])

    # 値の問題: 「..」・先頭の「/」・NUL を問題として集めることを確認する

    def test_dotdot_and_leading_slash_are_both_collected(self):
        result = path_join_check(["..", "/etc"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertEqual(result["path"], "")

    def test_nul_character_is_rejected(self):
        result = path_join_check(["a\x00b"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["path"], "")

    # 型エラー: list 以外と str 以外の要素は TypeError になることを確認する

    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            path_join_check("a/b")

    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            path_join_check(["a", 1])


if __name__ == "__main__":
    unittest.main()
