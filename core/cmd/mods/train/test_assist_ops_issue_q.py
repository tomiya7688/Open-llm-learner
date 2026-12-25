"""assist_ops_issue_q の試験です（Issue #147 の仕様検査 op）。

標準ライブラリの unittest だけを使い、ファイルや外部の状態には触れません。
"""

import unittest

import assist_ops_issue_q as ops


# {"責務":"正しい仕様の見本を作る","処理":["必須キーを全て持つ dict を返す"],"引数":{},"戻り値":"問題のない仕様の dict","エラー":"なし"}
def _good_spec():
    return {
        "name": "sample_module",
        "inputs": ["in.json"],
        "outputs": ["out.json"],
        "tests": 2,
        "design_doc": "docs/design/sample.md",
    }


# {"責務":"仕様検査の配信 op の動作を試験する","処理":["OPS の登録、正常系、欠落、型の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
class AssistOpsIssueQTest(unittest.TestCase):
    # OPS に utility_spec_check が登録されていることを確かめる
    def test_op_is_registered(self):
        self.assertIs(ops.OPS["utility_spec_check"], ops.run_spec_check)

    # 正しい仕様では問題の一覧が空で返ることを確かめる
    def test_good_spec_returns_empty_problems(self):
        result = ops.run_spec_check({"spec": _good_spec()})
        self.assertEqual(result, {"problems": []})

    # 問題のある仕様では、その問題が返ることを確かめる
    def test_bad_spec_returns_problems(self):
        spec = _good_spec()
        spec["tests"] = 0
        result = ops.run_spec_check({"spec": spec})
        self.assertEqual(result, {"problems": ["tests は 1 以上にしてください。"]})

    # params が dict でない時に TypeError になることを確かめる
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_spec_check(["spec"])

    # spec がない時に日本語の ValueError になることを確かめる
    def test_missing_spec_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            ops.run_spec_check({})
        self.assertEqual(str(ctx.exception), "spec がありません。")

    # spec が dict でない時は、検査の TypeError がそのまま伝わることを確かめる
    def test_non_dict_spec_propagates_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_spec_check({"spec": "name"})

    # 余分なキーがあっても検査に影響しないことを確かめる
    def test_extra_keys_are_ignored(self):
        result = ops.run_spec_check({"spec": _good_spec(), "note": "x"})
        self.assertEqual(result, {"problems": []})


if __name__ == "__main__":
    unittest.main()
