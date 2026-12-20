"""wire_keep_plan.run の試験です。正常系、必須キーの欠落、dict でない入力を確かめます。"""

import unittest

import wire_keep_plan


class TestWireKeepPlanRun(unittest.TestCase):
    # 正常系: 残す件数と削除対象の名前を含む文を text に入れて返すことを確かめる
    def test_run_returns_text_for_valid_plan(self):
        params = {"plan": {"keep": ["a", "b"], "delete": ["c", "d"]}}
        result = wire_keep_plan.run(params)
        self.assertIsInstance(result, dict)
        self.assertIn("text", result)
        self.assertIn("残すチェックポイントは 2 件", result["text"])
        self.assertIn("削除する対象は 2 件", result["text"])
        self.assertIn("c、d", result["text"])

    # 正常系: 削除対象が無い場合も説明文が返ることを確かめる
    def test_run_reports_no_delete_targets(self):
        result = wire_keep_plan.run({"plan": {"keep": ["a"], "delete": []}})
        self.assertIn("削除する対象はありません", result["text"])

    # 必須キーの欠落: plan が無ければ ValueError になることを確かめる
    def test_run_missing_plan_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_keep_plan.run({})

    # 必須キーの欠落: plan の中の keep が無ければ ValueError になることを確かめる
    def test_run_plan_without_keep_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_keep_plan.run({"plan": {"delete": []}})

    # dict でない入力: params が dict でなければ TypeError になることを確かめる
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (None, [], "plan", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire_keep_plan.run(bad)

    # dict でない入力: plan が dict でなければ TypeError になることを確かめる
    def test_run_non_dict_plan_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_keep_plan.run({"plan": ["keep", "delete"]})

    # 公開情報: OP_NAME が仕様どおりの名前であることを確かめる
    def test_op_name(self):
        self.assertEqual(wire_keep_plan.OP_NAME, "utility_keep_plan_op")


if __name__ == "__main__":
    unittest.main()
