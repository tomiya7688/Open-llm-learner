# assist_ops_issue_g（Issue #153）の試験。正常系、floor の既定値、型の誤り、必須項目の不足、登録表の名前を確かめる。
# {"責務":{"モジュール":"utility_budget_alloc の op を、正常系と誤りの両方、登録表の両方で確かめる"},
#  "処理":["正常な要求で parts と shares を確かめる","floor の既定値と指定を確かめる","型の誤りと必須項目の不足を確かめる","OPS に名前が登録されていることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops_issue_g  # noqa: E402


class AssistOpsIssueGTest(unittest.TestCase):
    # {"責務":{"test_normal_result":"正常な要求で parts と shares が返ることを確かめる"},"処理":["total 10、weights [1,1,1] で呼び、parts と shares を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_normal_result(self):
        result = assist_ops_issue_g.run_budget_alloc({"total": 10, "weights": [1, 1, 1]})
        self.assertEqual(result["parts"], [4, 3, 3])
        self.assertEqual(result["shares"], [0.4, 0.3, 0.3])
        self.assertEqual(sum(result["parts"]), 10)

    # {"責務":{"test_floor_default_zero":"floor を省いた時に 0 として扱われることを確かめる"},"処理":["floor を省いて呼び、下限 0 の配分と同じになるか確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_floor_default_zero(self):
        result = assist_ops_issue_g.run_budget_alloc({"total": 7, "weights": [2, 1]})
        self.assertEqual(result["parts"], [5, 2])

    # {"責務":{"test_floor_given":"floor を指定した時に下限が効くことを確かめる"},"処理":["floor 2 を付けて呼び、各部分が 2 以上か確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_floor_given(self):
        result = assist_ops_issue_g.run_budget_alloc({"total": 10, "weights": [1, 9], "floor": 2})
        self.assertTrue(all(p >= 2 for p in result["parts"]))
        self.assertEqual(sum(result["parts"]), 10)

    # {"責務":{"test_params_not_dict_type_error":"params が dict でない時に TypeError になることを確かめる"},"処理":["リストや None で呼び、TypeError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_params_not_dict_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_g.run_budget_alloc([10, [1, 1]])
        with self.assertRaises(TypeError):
            assist_ops_issue_g.run_budget_alloc(None)

    # {"責務":{"test_missing_keys_value_error":"total か weights が無い時に ValueError（日本語）になることを確かめる"},"処理":["各欠落の要求で呼び、ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_missing_keys_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_g.run_budget_alloc({"weights": [1, 1]})
        with self.assertRaises(ValueError):
            assist_ops_issue_g.run_budget_alloc({"total": 5})

    # {"責務":{"test_allocate_error_passes_through":"配分の誤り（全部 0 の重み）が ValueError のまま返ることを確かめる"},"処理":["全部 0 の weights で呼び、ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_allocate_error_passes_through(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_g.run_budget_alloc({"total": 5, "weights": [0, 0]})

    # {"責務":{"test_ops_registered":"OPS に utility_budget_alloc が登録されていることを確かめる"},"処理":["OPS の鍵と値が run_budget_alloc か確かめる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_ops_registered(self):
        self.assertIn("utility_budget_alloc", assist_ops_issue_g.OPS)
        self.assertIs(assist_ops_issue_g.OPS["utility_budget_alloc"], assist_ops_issue_g.run_budget_alloc)


if __name__ == "__main__":
    unittest.main()
