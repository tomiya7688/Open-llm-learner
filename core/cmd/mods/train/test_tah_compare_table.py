# tah_compare_table の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"損失順の表、最良の名前、同点の扱い、不正な行の検査を試験する"}}
import unittest

from tah_compare_table import compare_rows


class TahCompareTableTest(unittest.TestCase):
    # {"責務":{"TahCompareTableTest":"compare_rows の正常・境界・不正の入力を試験する"}}

    # 正常な例: 損失の小さい順に並び、最良との差が付く
    def test_sorted_table_and_best(self):
        rows = [
            {"name": "b", "loss": 2.5, "kv_bytes": 100},
            {"name": "a", "loss": 1.5, "kv_bytes": 200},
        ]
        out = compare_rows(rows)
        self.assertEqual(out["best"], "a")
        self.assertEqual([r["name"] for r in out["table"]], ["a", "b"])
        self.assertEqual(out["table"][0]["loss_diff_vs_best"], 0)
        self.assertAlmostEqual(out["table"][1]["loss_diff_vs_best"], 1.0)
        self.assertEqual(out["table"][1]["kv_bytes"], 100)

    # 境界の例: 同点は入力で先の要素が最良になり、表でも先に並ぶ
    def test_tie_keeps_earlier_row_first(self):
        rows = [
            {"name": "first", "loss": 1.0, "kv_bytes": 1},
            {"name": "second", "loss": 1.0, "kv_bytes": 2},
        ]
        out = compare_rows(rows)
        self.assertEqual(out["best"], "first")
        self.assertEqual([r["name"] for r in out["table"]], ["first", "second"])

    # 境界の例: 1 件だけなら、その行が最良で差は 0
    def test_single_row(self):
        out = compare_rows([{"name": "only", "loss": 0, "kv_bytes": 0}])
        self.assertEqual(out["best"], "only")
        self.assertEqual(out["table"][0]["loss_diff_vs_best"], 0)

    # 不正な例: 空の一覧は ValueError
    def test_empty_rows_raise_value_error(self):
        with self.assertRaises(ValueError):
            compare_rows([])

    # 不正な例: 必須キーの欠け、負の kv_bytes、NaN の損失は ValueError
    def test_invalid_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            compare_rows([{"name": "a", "loss": 1.0}])
        with self.assertRaises(ValueError):
            compare_rows([{"name": "a", "loss": 1.0, "kv_bytes": -1}])
        with self.assertRaises(ValueError):
            compare_rows([{"name": "a", "loss": float("nan"), "kv_bytes": 1}])

    # 不正な例: 型違い（行が辞書でない、name が文字列でない、loss が bool）は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            compare_rows(["not a dict"])
        with self.assertRaises(TypeError):
            compare_rows([{"name": 1, "loss": 1.0, "kv_bytes": 1}])
        with self.assertRaises(TypeError):
            compare_rows([{"name": "a", "loss": True, "kv_bytes": 1}])


if __name__ == "__main__":
    unittest.main()
