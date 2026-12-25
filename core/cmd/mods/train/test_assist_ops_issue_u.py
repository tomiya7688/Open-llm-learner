# Issue #151 の操作層（assist_ops_issue_u.py）の試験
# 操作の入出力の形、欠落・型不正時の例外、命中率の返り値を確かめる
import unittest

import assist_ops_issue_u as ops


class RunMemoryRunTest(unittest.TestCase):
    # 鍵の列を順に参照・格納する操作を確かめる

    def test_lookups_are_recorded_before_store(self):
        # 参照は格納より前の状態で記録される
        result = ops.run_memory_run({"levels": [1, 1], "keys": ["a", "b", "a"]})
        self.assertEqual(result["lookups"], [None, None, 1])

    def test_final_items_match_memory_state(self):
        # 最終的な項目は、格納の順に従った位置とレベルを持つ
        result = ops.run_memory_run({"levels": [1, 1], "keys": ["a", "b", "a"]})
        items = sorted(result["items"], key=lambda item: item["key"])
        self.assertEqual(
            items,
            [
                {"key": "a", "level": 1, "tick": 2},
                {"key": "b", "level": 0, "tick": 1},
            ],
        )

    def test_empty_keys_give_empty_result(self):
        # 鍵が無ければ項目も参照結果も空になる
        result = ops.run_memory_run({"levels": [2], "keys": []})
        self.assertEqual(result, {"items": [], "lookups": []})

    def test_missing_levels_raises_value_error(self):
        # levels が無ければ ValueError にする
        with self.assertRaises(ValueError):
            ops.run_memory_run({"keys": ["a"]})

    def test_missing_keys_raises_value_error(self):
        # keys が無ければ ValueError にする
        with self.assertRaises(ValueError):
            ops.run_memory_run({"levels": [1]})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でなければ TypeError にする
        with self.assertRaises(TypeError):
            ops.run_memory_run([1, 2])

    def test_keys_not_list_raises_type_error(self):
        # keys が list でなければ TypeError にする
        with self.assertRaises(TypeError):
            ops.run_memory_run({"levels": [1], "keys": "abc"})

    def test_non_string_key_raises_value_error(self):
        # 各鍵が文字列でなければ ValueError にする
        with self.assertRaises(ValueError):
            ops.run_memory_run({"levels": [1], "keys": ["a", 2]})


class RunHitRateTest(unittest.TestCase):
    # 命中率の操作を確かめる

    def test_rate_is_rounded_hit_rate(self):
        # 命中率は小数第4位までの値で返る
        self.assertEqual(ops.run_hit_rate({"hits": 1, "lookups": 3}), {"rate": 0.3333})

    def test_missing_hits_raises_value_error(self):
        # hits が無ければ ValueError にする
        with self.assertRaises(ValueError):
            ops.run_hit_rate({"lookups": 3})

    def test_missing_lookups_raises_value_error(self):
        # lookups が無ければ ValueError にする
        with self.assertRaises(ValueError):
            ops.run_hit_rate({"hits": 1})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でなければ TypeError にする
        with self.assertRaises(TypeError):
            ops.run_hit_rate(None)


class OpsTableTest(unittest.TestCase):
    # 操作の対応表を確かめる

    def test_ops_table_maps_both_operations(self):
        # 対応表は 2 つの操作名を正しい関数へ結ぶ
        self.assertEqual(
            ops.OPS,
            {"utility_memory_run": ops.run_memory_run, "utility_hit_rate": ops.run_hit_rate},
        )


if __name__ == "__main__":
    unittest.main()
