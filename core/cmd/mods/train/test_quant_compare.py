# 量子化の比較一覧（quant_compare.py・U1312）の試験。一行ずつ並ぶ・未評価の表示・方式名の順・入力の不変・空の一覧を確かめる。
# {"責務":{"QuantCompareTest":"比較一覧の行の数と順、未評価の表示、入力の評価が変わらないこと、空の一覧と誤りの拒否を確かめる"}}
import unittest

import budget_plan
import quant_compare

METHODS = ["q4_0", "fp32", "int8", "fp16"]  # 既存の大きさの表の方式（順は方式名と揃えない）


class QuantCompareTest(unittest.TestCase):
    # {"責務":{"test_one_row_per_method_in_name_order":"方式ごとに一行ずつ、方式名の順に並ぶ"}}
    def test_one_row_per_method_in_name_order(self):
        rows = quant_compare.compare_rows(METHODS)
        self.assertEqual(len(rows), len(METHODS))
        self.assertEqual([r["方式"] for r in rows], sorted(METHODS))
        for r in rows:
            self.assertEqual(r["大きさ"], budget_plan.BYTES_PER_WEIGHT[r["方式"]])

    # {"責務":{"test_missing_evaluation_shows_not_evaluated":"評価が無い方式（キー無し・None）は「未評価」と示す"}}
    def test_missing_evaluation_shows_not_evaluated(self):
        rows = quant_compare.compare_rows(METHODS, {"int8": 1.25, "fp16": None})
        by_name = {r["方式"]: r["評価"] for r in rows}
        self.assertEqual(by_name["int8"], 1.25)
        self.assertEqual(by_name["fp16"], quant_compare.NOT_EVALUATED)
        self.assertEqual(by_name["q4_0"], quant_compare.NOT_EVALUATED)
        self.assertEqual(by_name["fp32"], quant_compare.NOT_EVALUATED)

    # {"責務":{"test_zero_evaluation_is_kept":"評価の 0 は未評価と混同せず、そのまま表示する"}}
    def test_zero_evaluation_is_kept(self):
        rows = quant_compare.compare_rows(["fp16"], {"fp16": 0.0})
        self.assertEqual(rows[0]["評価"], 0.0)

    # {"責務":{"test_input_evaluations_are_unchanged":"一覧を作る前後で、入力の評価と大きさの辞書が同じ"}}
    def test_input_evaluations_are_unchanged(self):
        evals = {"int8": 1.25, "q4_0": 2.5}
        sizes = dict(budget_plan.BYTES_PER_WEIGHT)
        before_evals, before_sizes = dict(evals), dict(sizes)
        quant_compare.compare_rows(METHODS, evals, sizes)
        self.assertEqual(evals, before_evals)
        self.assertEqual(sizes, before_sizes)

    # {"責務":{"test_empty_methods_returns_empty":"方式の一覧が空なら空の一覧を返す"}}
    def test_empty_methods_returns_empty(self):
        self.assertEqual(quant_compare.compare_rows([]), [])
        self.assertEqual(quant_compare.compare_rows([], {"fp16": 1.0}), [])

    # {"責務":{"test_rejects_bad_input":"方式の一覧の型・方式名の型・未知の方式は ValueError"}}
    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            quant_compare.compare_rows("fp16")
        with self.assertRaises(ValueError):
            quant_compare.compare_rows([1])
        with self.assertRaises(ValueError):
            quant_compare.compare_rows(["nope"])


if __name__ == "__main__":
    unittest.main()
