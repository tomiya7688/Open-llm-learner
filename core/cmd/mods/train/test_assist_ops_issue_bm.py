# assist_ops_issue_bm（ComfyUI ワークフロー検査の要求の入口）の試験。
import unittest

import assist_ops_issue_bm


class RunComfyCheckTest(unittest.TestCase):

    def test_op_table_maps_name_to_function(self):
        # 操作名 utility_comfy_check が run_comfy_check に対応する
        self.assertIs(assist_ops_issue_bm.OPS["utility_comfy_check"], assist_ops_issue_bm.run_comfy_check)

    def test_valid_workflow_returns_result(self):
        # 正しいワークフローは result の中に ok と順序を入れて返す
        params = {"workflow": {"1": {"class_type": "A", "inputs": {}},
                               "2": {"class_type": "B", "inputs": {"x": ["1", 0]}}}}
        out = assist_ops_issue_bm.run_comfy_check(params)
        self.assertTrue(out["result"]["ok"])
        self.assertEqual(out["result"]["order"], ["1", "2"])

    def test_cycle_is_reported_in_result(self):
        # 循環は例外ではなく、result の ok が false として返る
        params = {"workflow": {"1": {"class_type": "A", "inputs": {"x": ["1", 0]}}}}
        out = assist_ops_issue_bm.run_comfy_check(params)
        self.assertFalse(out["result"]["ok"])
        self.assertEqual(out["result"]["order"], [])

    def test_non_dict_params_raises_type_error(self):
        # 要求が辞書でなければ TypeError
        for bad in (None, [], "workflow"):
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    assist_ops_issue_bm.run_comfy_check(bad)

    def test_missing_workflow_raises_value_error(self):
        # workflow が無ければ ValueError（日本語の説明つき）
        with self.assertRaises(ValueError) as cm:
            assist_ops_issue_bm.run_comfy_check({})
        self.assertIn("workflow", str(cm.exception))

    def test_invalid_workflow_type_propagates_value_error(self):
        # ワークフローの型の誤りは check_workflow の ValueError をそのまま返す
        with self.assertRaises(ValueError):
            assist_ops_issue_bm.run_comfy_check({"workflow": ["not", "dict"]})

    def test_extra_keys_are_ignored(self):
        # 余分な項目は無視し、結果は result の1項目だけになる
        params = {"workflow": {}, "extra": 1}
        out = assist_ops_issue_bm.run_comfy_check(params)
        self.assertEqual(set(out), {"result"})
        self.assertTrue(out["result"]["ok"])


if __name__ == "__main__":
    unittest.main()
