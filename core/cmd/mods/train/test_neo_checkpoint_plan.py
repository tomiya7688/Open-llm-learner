# neo_checkpoint_plan の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"再開地点の選択、境界値、崩れた一覧、空の一覧、負の step を試験する"}}
import unittest

from neo_checkpoint_plan import resume_point


class ResumePointTest(unittest.TestCase):
    # {"責務":{"ResumePointTest":"resume_point の選択結果と拒否する入力を試験する"}}

    # 試験名: wanted_step 以下で最大のチェックポイントを返す
    def test_returns_largest_at_or_below_wanted(self):
        self.assertEqual(resume_point([100, 200, 300], 250), 200)
        self.assertEqual(resume_point([100, 200, 300], 1000), 300)

    # 試験名: wanted_step とちょうど同じ値は再開地点になる
    def test_exact_match_is_returned(self):
        self.assertEqual(resume_point([100, 200, 300], 200), 200)

    # 試験名: 最小のチェックポイントより前は None になる
    def test_none_when_all_checkpoints_are_above(self):
        self.assertIsNone(resume_point([100, 200], 99))

    # 試験名: 空のリストは None になる
    def test_empty_list_returns_none(self):
        self.assertIsNone(resume_point([], 10))

    # 試験名: wanted_step が 0 でも正常に判定する
    def test_zero_wanted_step(self):
        self.assertIsNone(resume_point([1, 2], 0))
        self.assertEqual(resume_point([1, 2], 2), 2)

    # 試験名: 昇順でない、または重複があると ValueError になる
    def test_unsorted_or_duplicate_raises_value_error(self):
        for bad in [[2, 1], [1, 1, 2], [3, 2, 5]]:
            with self.subTest(checkpoints=bad):
                with self.assertRaises(ValueError):
                    resume_point(bad, 5)

    # 試験名: 正の整数でない要素は ValueError になる
    def test_non_positive_item_raises_value_error(self):
        for bad in [[0, 1], [-1, 2]]:
            with self.subTest(checkpoints=bad):
                with self.assertRaises(ValueError):
                    resume_point(bad, 5)

    # 試験名: 型違いは TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            resume_point((1, 2), 1)
        with self.assertRaises(TypeError):
            resume_point([1, 2.5], 1)
        with self.assertRaises(TypeError):
            resume_point([True], 1)
        with self.assertRaises(TypeError):
            resume_point([1, 2], "1")

    # 試験名: wanted_step が負なら ValueError になる
    def test_negative_wanted_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            resume_point([1, 2], -1)

    # 試験名: 入力のリストは変更されない
    def test_input_is_not_modified(self):
        checkpoints = [1, 5, 9]
        resume_point(checkpoints, 6)
        self.assertEqual(checkpoints, [1, 5, 9])


if __name__ == "__main__":
    unittest.main()
