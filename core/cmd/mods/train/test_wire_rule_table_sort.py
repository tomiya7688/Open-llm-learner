"""wire_rule_table_sort の配信 op の試験です。"""

import unittest

from wire_rule_table_sort import OP_NAME, run


class WireRuleTableSortTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_rule_table_sort_op")

    def test_sort_by_target(self):
        # target の値で昇順に並ぶか確かめる
        rows = [{"rule_kind": "b", "target": "z"}, {"rule_kind": "a", "target": "m"}]
        self.assertEqual(
            run({"rows": rows, "key": "target"}),
            {"rows": [{"rule_kind": "a", "target": "m"}, {"rule_kind": "b", "target": "z"}]},
        )

    def test_sort_by_rule_kind_is_stable(self):
        # rule_kind で並べ、同じ値の行は入力の順を保つか確かめる
        rows = [
            {"rule_kind": "x", "target": "1"},
            {"rule_kind": "a", "target": "2"},
            {"rule_kind": "x", "target": "3"},
        ]
        self.assertEqual(
            run({"rows": rows, "key": "rule_kind"}),
            {
                "rows": [
                    {"rule_kind": "a", "target": "2"},
                    {"rule_kind": "x", "target": "1"},
                    {"rule_kind": "x", "target": "3"},
                ]
            },
        )

    def test_input_rows_not_modified(self):
        # 入力の list が並び替えられないことを確かめる
        rows = [{"rule_kind": "b", "target": "1"}, {"rule_kind": "a", "target": "2"}]
        run({"rows": rows, "key": "rule_kind"})
        self.assertEqual(rows[0]["rule_kind"], "b")

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("rows", []), ("key", "target")])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"key": "target"})
        with self.assertRaises(ValueError):
            run({"rows": []})

    def test_rows_not_list_raises_type_error(self):
        # rows が list でなければ TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"rows": ({"target": "a"},), "key": "target"})

    def test_invalid_key_raises_value_error(self):
        # 許されない key は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"rows": [], "key": "other"})


if __name__ == "__main__":
    unittest.main()
