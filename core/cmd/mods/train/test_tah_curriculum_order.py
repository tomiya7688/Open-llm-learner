# tah_curriculum_order の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"易しい順の並べ替えと段階の分割、不正な入力の拒否を試験する"}}
import unittest

from tah_curriculum_order import order_by_difficulty, stage_plan


class OrderByDifficultyTest(unittest.TestCase):
    # {"責務":{"OrderByDifficultyTest":"order_by_difficulty の並びとスコア、拒否する入力を試験する"}}

    # 語の文字数の平均が小さいほど先に並ぶ
    def test_shorter_words_come_first(self):
        result = order_by_difficulty(["a bb ccc", "a a", "abcdef"])
        self.assertEqual(result["scores"], [2.0, 1.0, 6.0])
        self.assertEqual(result["order"], [1, 0, 2])

    # 同点の文書は元の順を保つ（安定ソート）
    def test_ties_keep_original_order(self):
        result = order_by_difficulty(["xy", "ab", "cd"])
        self.assertEqual(result["order"], [0, 1, 2])

    # 文字の種類数の比（unique_char_ratio）でも並べられる
    def test_unique_char_ratio_stat(self):
        result = order_by_difficulty(["aaaa", "abcd"], stat="unique_char_ratio")
        self.assertEqual(result["scores"], [0.25, 1.0])
        self.assertEqual(result["order"], [0, 1])

    # 文書が 1 件だけでも並びは [0]
    def test_single_text(self):
        result = order_by_difficulty(["hello world"])
        self.assertEqual(result["order"], [0])

    # 空の列、対応しない統計名は拒否する
    def test_rejects_empty_list_and_bad_stat(self):
        with self.assertRaises(ValueError):
            order_by_difficulty([])
        with self.assertRaises(ValueError):
            order_by_difficulty(["a b"], stat="unknown")

    # 語が無い文書（空白だけ）は拒否する
    def test_rejects_text_without_words(self):
        with self.assertRaises(ValueError):
            order_by_difficulty(["a b", "   "])

    # 型が違う入力は TypeError にする
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            order_by_difficulty("abc")
        with self.assertRaises(TypeError):
            order_by_difficulty([1, 2])


class StagePlanTest(unittest.TestCase):
    # {"責務":{"StagePlanTest":"stage_plan の累積の段階、境界、拒否する入力を試験する"}}

    # 段階は易しい方から累積で増え、最後は全件になる
    def test_cumulative_stages(self):
        plan = stage_plan([3, 0, 2, 1], 2)
        self.assertEqual(plan["stages"], [[3, 0], [3, 0, 2, 1]])

    # 件数が割り切れない時も最後は全件になる（天井除算）
    def test_uneven_division_ends_with_all(self):
        plan = stage_plan([0, 1, 2, 3, 4], 3)
        self.assertEqual([len(s) for s in plan["stages"]], [2, 4, 5])
        self.assertEqual(plan["stages"][-1], [0, 1, 2, 3, 4])

    # 段階数 1 は全件だけを一つ返す
    def test_single_stage_is_all(self):
        plan = stage_plan([2, 0, 1], 1)
        self.assertEqual(plan["stages"], [[2, 0, 1]])

    # 段階数が件数より多い時も、最後の段階は全件になる
    def test_more_stages_than_items(self):
        plan = stage_plan([1, 0], 4)
        self.assertEqual(plan["stages"][-1], [1, 0])
        self.assertEqual(len(plan["stages"]), 4)

    # 段階数が 0 以下、order が空の時は拒否する
    def test_rejects_bad_stages_and_empty_order(self):
        with self.assertRaises(ValueError):
            stage_plan([0, 1], 0)
        with self.assertRaises(ValueError):
            stage_plan([], 2)

    # 段階数が整数でない、order の要素が整数でない時は TypeError にする
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            stage_plan([0, 1], 2.0)
        with self.assertRaises(TypeError):
            stage_plan([0, "1"], 2)
        with self.assertRaises(TypeError):
            stage_plan([0, True], 2)


if __name__ == "__main__":
    unittest.main()
