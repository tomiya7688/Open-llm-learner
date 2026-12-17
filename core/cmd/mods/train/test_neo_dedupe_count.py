"""neo_dedupe_count の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_dedupe_count import dedupe_counts


class TestDedupeCounts(unittest.TestCase):
    # 正常系: 重複のある一覧で一意な件数と重複件数を返すこと
    def test_counts_unique_and_duplicates(self):
        self.assertEqual(dedupe_counts(["a", "b", "a", "a", "c"]), (3, 2))

    # 正常系: 重複が無い一覧と空の一覧
    def test_no_duplicates_and_empty(self):
        self.assertEqual(dedupe_counts(["x", "y"]), (2, 0))
        self.assertEqual(dedupe_counts([]), (0, 0))

    # 拒否系: 要素に str 以外があれば TypeError
    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            dedupe_counts(["a", 1])

    # 拒否系: list でなければ TypeError
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            dedupe_counts("abc")


if __name__ == "__main__":
    unittest.main()
