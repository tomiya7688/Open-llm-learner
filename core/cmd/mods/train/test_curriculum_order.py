# curriculum_order の試験（Issue #142）。昇順、同じ長さの安定性、空の入力、非文字列の TypeError を確かめる。
# 外部への通信・保存は行わない。
# {"責務":{"TestCurriculumOrder":"curriculum_order の並び順・安定性・入力検査を確かめる"},
#  "処理":["昇順になることを確かめる","同じ長さの要素が元の順を保つことを確かめる","空の入力で空の列になることを確かめる","非文字列で TypeError になることを確かめる"],
#  "補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_curriculum_order -q"}
import unittest

from curriculum_order import curriculum_order


class TestCurriculumOrder(unittest.TestCase):
    # 文字数の昇順に index が並ぶことを確かめる
    def test_ascending_by_length(self):
        texts = ["ccc", "a", "bb"]
        self.assertEqual(curriculum_order(texts), [1, 2, 0])

    # 同じ長さの要素は元の順（index の小さい順）を保つことを確かめる
    def test_stable_for_equal_lengths(self):
        texts = ["bb", "aa", "c", "dd", "e"]
        self.assertEqual(curriculum_order(texts), [2, 4, 0, 1, 3])

    # 空の入力では空の列を返すことを確かめる
    def test_empty_input(self):
        self.assertEqual(curriculum_order([]), [])

    # 非文字列の要素があれば TypeError にすることを確かめる
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            curriculum_order(["abc", 123])
        with self.assertRaises(TypeError):
            curriculum_order(["abc", None])


if __name__ == "__main__":
    unittest.main()
