"""assist_ops_issue_ac の単体試験。

実行は core/cmd/mods/train で `python3 -m unittest test_assist_ops_issue_ac -q` を使います。
"""

import unittest

from assist_ops_issue_ac import OPS, run_shard_lookup, run_shard_size


class RunShardLookupTest(unittest.TestCase):
    # utility_shard_lookup の入出力の試験

    def test_returns_ids_for_key(self):
        # 存在するキーの ID 列を ids キーで返す
        params = {"entries": [("a", 1), ("b", 2), ("a", 3)], "key": "a"}
        self.assertEqual(run_shard_lookup(params), {"ids": [1, 3]})

    def test_missing_key_returns_empty_ids(self):
        # 無いキーは空の ids を返す
        params = {"entries": [("a", 1)], "key": "z"}
        self.assertEqual(run_shard_lookup(params), {"ids": []})

    def test_missing_entries_raises_value_error(self):
        # entries が無ければ日本語の ValueError
        with self.assertRaisesRegex(ValueError, "entries"):
            run_shard_lookup({"key": "a"})

    def test_missing_key_raises_value_error(self):
        # key が無ければ日本語の ValueError
        with self.assertRaisesRegex(ValueError, "key"):
            run_shard_lookup({"entries": []})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でなければ TypeError
        with self.assertRaises(TypeError):
            run_shard_lookup(["entries", "key"])

    def test_invalid_entry_propagates_value_error(self):
        # 不正な ID は索引作成の ValueError がそのまま出る
        with self.assertRaises(ValueError):
            run_shard_lookup({"entries": [("a", "1")], "key": "a"})


class RunShardSizeTest(unittest.TestCase):
    # utility_shard_size の入出力の試験

    def test_returns_plan(self):
        # 分布から plan キーの提案を返す
        params = {"lengths": list(range(1, 11)), "lower": 1, "upper": 100, "quantiles": [0.5, 0.9]}
        self.assertEqual(run_shard_size(params), {"plan": {"size": 5, "candidates": [5, 9]}})

    def test_missing_key_raises_value_error(self):
        # 必要キーが無ければ日本語の ValueError
        with self.assertRaisesRegex(ValueError, "quantiles"):
            run_shard_size({"lengths": [1], "lower": 1, "upper": 2})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でなければ TypeError
        with self.assertRaises(TypeError):
            run_shard_size(None)

    def test_invalid_bounds_propagate_value_error(self):
        # 下限が上限より大きい場合は ValueError がそのまま出る
        params = {"lengths": [1, 2], "lower": 9, "upper": 3, "quantiles": [0.5]}
        with self.assertRaises(ValueError):
            run_shard_size(params)


class OpsTableTest(unittest.TestCase):
    # OPS の登録内容の試験

    def test_ops_names_and_functions(self):
        # 操作名と実行関数の対応が正しい
        self.assertEqual(
            OPS,
            {"utility_shard_lookup": run_shard_lookup, "utility_shard_size": run_shard_size},
        )


if __name__ == "__main__":
    unittest.main()
