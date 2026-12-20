"""rule_table_sort モジュールの単体試験。"""

import unittest

from rule_table_sort import sort_rule_rows


# RuleTableSortTest
# {
#   "責務": "sort_rule_rows の並び替え、安定性、不正入力の例外を検査する。",
#   "処理": "各試験メソッドが入力を作り、戻り値と例外を確認する。",
#   "引数": "なし（unittest が呼び出す）。",
#   "戻り値": "なし。",
#   "副作用": "なし。",
#   "エラー": "期待と異なれば unittest の失敗になる。",
#   "補足": "試験件数は 13 件。"
# }
class RuleTableSortTest(unittest.TestCase):

    # 並び替えが rule_kind の昇順になることを確認する。
    def test_sorts_by_rule_kind(self):
        rows = [{"rule_kind": "b"}, {"rule_kind": "a"}, {"rule_kind": "c"}]
        out = sort_rule_rows(rows, "rule_kind")
        self.assertEqual([r["rule_kind"] for r in out], ["a", "b", "c"])

    # 並び替えが target の昇順になることを確認する。
    def test_sorts_by_target(self):
        rows = [{"target": "z", "n": 1}, {"target": "m", "n": 2}]
        out = sort_rule_rows(rows, "target")
        self.assertEqual([r["target"] for r in out], ["m", "z"])

    # 同じ値の行は入力の順を保つことを確認する。
    def test_stable_for_equal_values(self):
        rows = [
            {"rule_kind": "x", "id": 1},
            {"rule_kind": "a", "id": 2},
            {"rule_kind": "x", "id": 3},
            {"rule_kind": "a", "id": 4},
        ]
        out = sort_rule_rows(rows, "rule_kind")
        self.assertEqual([r["id"] for r in out], [2, 4, 1, 3])

    # 入力の list と dict が変更されないことを確認する。
    def test_does_not_mutate_input(self):
        rows = [{"rule_kind": "b"}, {"rule_kind": "a"}]
        snapshot = [dict(r) for r in rows]
        original_order = list(rows)
        out = sort_rule_rows(rows, "rule_kind")
        self.assertEqual(rows, snapshot)
        self.assertEqual(rows, original_order)
        self.assertIsNot(out, rows)

    # 空の list は空の list を返すことを確認する。
    def test_empty_list(self):
        self.assertEqual(sort_rule_rows([], "target"), [])

    # 要素が 1 件の場合もそのまま返すことを確認する。
    def test_single_row(self):
        rows = [{"target": "t"}]
        self.assertEqual(sort_rule_rows(rows, "target"), [{"target": "t"}])

    # rows が list でなければ TypeError になることを確認する。
    def test_rows_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            sort_rule_rows(("a",), "target")
        with self.assertRaises(TypeError):
            sort_rule_rows(None, "target")

    # 要素が dict でなければ TypeError になることを確認する。
    def test_element_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            sort_rule_rows([{"target": "a"}, "b"], "target")

    # 許されない key は ValueError になることを確認する。
    def test_invalid_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            sort_rule_rows([{"target": "a"}], "name")

    # 文字列以外の key は ValueError になることを確認する。
    def test_non_string_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            sort_rule_rows([{"target": "a"}], None)

    # 検査の順は rows の型が先であることを確認する。
    def test_rows_checked_before_key(self):
        with self.assertRaises(TypeError):
            sort_rule_rows("bad", "name")

    # 数値の値も昇順に並ぶことを確認する。
    def test_sorts_numeric_values(self):
        rows = [{"target": 3}, {"target": 1}, {"target": 2}]
        out = sort_rule_rows(rows, "target")
        self.assertEqual([r["target"] for r in out], [1, 2, 3])

    # 戻り値の要素が入力と同じ dict を指す（浅いコピー）ことを確認する。
    def test_elements_are_same_objects(self):
        rows = [{"target": "b"}, {"target": "a"}]
        out = sort_rule_rows(rows, "target")
        self.assertIs(out[0], rows[1])


if __name__ == "__main__":
    unittest.main()
