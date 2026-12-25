"""assist_ops_issue_ai.py の単体試験です。"""

import unittest

import assist_ops_issue_ai


# {"責務":"停止計画 op の要求の辞書を作る補助","処理":["tree と root を持つ辞書を返す"],"引数":{},"戻り値":"木 1→[2] を持つ要求の辞書","副作用":"なし","エラー":"なし"}
def _sample_params():
    return {
        "tree": {
            "1": {"parent": None, "children": ["2"]},
            "2": {"parent": "1", "children": []},
        },
        "root": "1",
    }


class AssistOpsIssueAiTest(unittest.TestCase):

    # {"責務":"op 名の登録を検証する","処理":["utility_stop_plan が登録されていることを確かめる"],"引数":{},"戻り値":"なし","エラー":"登録が無い場合は失敗する"}
    def test_op_is_registered(self):
        self.assertIs(assist_ops_issue_ai.OPS["utility_stop_plan"], assist_ops_issue_ai.run_stop_plan)

    # {"責務":"停止計画の要約が返ることを検証する","処理":["2件の木で summary の件数と手順を確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が一致しない場合は失敗する"}
    def test_returns_summary_of_stop_order(self):
        got = assist_ops_issue_ai.run_stop_plan(_sample_params())
        self.assertEqual(
            got,
            {"summary": {"count": 2, "steps": ["子プロセス 2 を止める", "根のプロセス 1 を止める"]}},
        )

    # {"責務":"根だけの木の要約を検証する","処理":["根1件の木で件数1を確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が一致しない場合は失敗する"}
    def test_single_root_summary(self):
        params = {"tree": {"5": {"parent": None, "children": []}}, "root": "5"}
        got = assist_ops_issue_ai.run_stop_plan(params)
        self.assertEqual(got, {"summary": {"count": 1, "steps": ["根のプロセス 5 を止める"]}})

    # {"責務":"辞書でない要求の拒否を検証する","処理":["リストを渡した時に TypeError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_ai.run_stop_plan([1, 2])

    # {"責務":"tree の欠落の拒否を検証する","処理":["root だけの要求で ValueError と項目名を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合や項目名が違う場合は失敗する"}
    def test_missing_tree_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ai.run_stop_plan({"root": "1"})
        self.assertIn("tree", str(ctx.exception))

    # {"責務":"root の欠落の拒否を検証する","処理":["tree だけの要求で ValueError と項目名を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合や項目名が違う場合は失敗する"}
    def test_missing_root_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ai.run_stop_plan({"tree": {}})
        self.assertIn("root", str(ctx.exception))

    # {"責務":"木に無い根の拒否が入口まで伝わることを検証する","処理":["存在しない root で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_unknown_root_propagates_value_error(self):
        params = _sample_params()
        params["root"] = "9"
        with self.assertRaises(ValueError):
            assist_ops_issue_ai.run_stop_plan(params)


if __name__ == "__main__":
    unittest.main()
