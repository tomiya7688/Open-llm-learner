"""eval_overlap.find_eval_overlap の単体試験。"""

import unittest

from eval_overlap import find_eval_overlap


class FindEvalOverlapTest(unittest.TestCase):
    # 一致: 評価データの行が学習データと同じなら、その行番号を入力順に返す。
    def test_returns_indices_of_matching_eval_lines_in_order(self):
        train = ["りんご", "みかん"]
        evals = ["ばなな", "りんご", "いちご", "みかん"]
        self.assertEqual(find_eval_overlap(train, evals), [1, 3])

    # 前後の空白: 前後の空白を除いて同じ文字列なら一致とみなす。
    def test_ignores_leading_and_trailing_whitespace(self):
        train = ["  りんご\t", "みかん\n"]
        evals = ["りんご", "  みかん  "]
        self.assertEqual(find_eval_overlap(train, evals), [0, 1])

    # 空行: 空行や空白のみの行は比較せず、一致にも含めない。
    def test_blank_lines_are_never_matched(self):
        train = ["", "   ", "りんご"]
        evals = ["", "   ", "りんご", "\t"]
        self.assertEqual(find_eval_overlap(train, evals), [2])

    # 不一致: 一致する行が無ければ空の list を返す。
    def test_returns_empty_list_when_no_overlap(self):
        self.assertEqual(find_eval_overlap(["a"], ["b", "c"]), [])

    # 空入力: どちらかが空なら一致は無い。
    def test_empty_inputs_return_empty_list(self):
        self.assertEqual(find_eval_overlap([], ["a"]), [])
        self.assertEqual(find_eval_overlap(["a"], []), [])
        self.assertEqual(find_eval_overlap([], []), [])

    # 重複: 学習データに同じ行が複数あっても、評価側の番号は 1 回ずつ返す。
    def test_duplicate_train_lines_do_not_duplicate_indices(self):
        self.assertEqual(find_eval_overlap(["a", "a", " a "], ["a"]), [0])

    # 重複: 評価データに同じ行が複数あれば、それぞれの番号を返す。
    def test_duplicate_eval_lines_each_reported(self):
        self.assertEqual(find_eval_overlap(["a"], ["a", "x", "a"]), [0, 2])

    # 区別: 大文字小文字や内部の空白の違いは別の行として扱う。
    def test_case_and_inner_spaces_are_significant(self):
        self.assertEqual(find_eval_overlap(["Abc"], ["abc", "A bc"]), [])

    # 引数を変えない: 入力の list は呼び出し後も同じ内容のまま。
    def test_does_not_mutate_inputs(self):
        train = [" a ", "b"]
        evals = ["a", " c "]
        find_eval_overlap(train, evals)
        self.assertEqual(train, [" a ", "b"])
        self.assertEqual(evals, ["a", " c "])

    # エラー: train_lines が list でなければ TypeError。
    def test_train_lines_not_list_raises_type_error(self):
        for bad in ("abc", ("a",), None, {"a"}):
            with self.subTest(train_lines=bad):
                with self.assertRaises(TypeError):
                    find_eval_overlap(bad, ["a"])

    # エラー: eval_lines が list でなければ TypeError。
    def test_eval_lines_not_list_raises_type_error(self):
        for bad in ("abc", ("a",), None, 1):
            with self.subTest(eval_lines=bad):
                with self.assertRaises(TypeError):
                    find_eval_overlap(["a"], bad)

    # エラー: 要素に str 以外が含まれる場合も TypeError。
    def test_non_str_elements_raise_type_error(self):
        with self.assertRaises(TypeError):
            find_eval_overlap(["a", 1], ["a"])
        with self.assertRaises(TypeError):
            find_eval_overlap(["a"], ["a", None])


if __name__ == "__main__":
    unittest.main()
