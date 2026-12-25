"""assist_ops_issue_y の試験。"""

import unittest

from assist_ops_issue_y import OPS, run_tsn_compare, run_tsn_plan


class OpsTableTest(unittest.TestCase):
    # 操作名の対応表に2つの操作が登録されていることを確認する
    def test_ops_keys(self):
        self.assertEqual(set(OPS), {"utility_tsn_compare", "utility_tsn_plan"})

    # 対応表の関数が想定の関数を指していることを確認する
    def test_ops_targets(self):
        self.assertIs(OPS["utility_tsn_compare"], run_tsn_compare)
        self.assertIs(OPS["utility_tsn_plan"], run_tsn_plan)


class RunTsnCompareTest(unittest.TestCase):
    # 正しい入力で result に比較結果が入ることを確認する
    def test_compare_result(self):
        params = {"runs": [{"name": "a", "score": 0.1}, {"name": "b", "score": 0.7}]}
        self.assertEqual(run_tsn_compare(params), {"result": {"best": "b", "ranking": ["b", "a"]}})

    # params が辞書でないと TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_tsn_compare([])

    # runs キーが無いと ValueError になることを確認する
    def test_missing_runs_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_tsn_compare({})


class RunTsnPlanTest(unittest.TestCase):
    # 正しい入力で plan に計画結果が入ることを確認する
    def test_plan_result(self):
        self.assertEqual(run_tsn_plan({"budget": 10, "layers": 3}), {"plan": {"per_layer": 3, "total": 9}})

    # params が辞書でないと TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_tsn_plan(None)

    # 必須キーが不足すると ValueError になり、不足キー名がメッセージに含まれることを確認する
    def test_missing_keys_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_tsn_plan({"budget": 10})
        self.assertIn("layers", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
