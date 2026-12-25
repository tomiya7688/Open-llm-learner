"""assist_ops_issue_ae.py の単体試験です。"""

import unittest

import assist_ops_issue_ae


# {"責務":"見積もり照合 op の入口の挙動を検証する","処理":["単一の照合と記録の集計の結果を確かめる","不正な要求の例外を確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class AssistOpsIssueAeTest(unittest.TestCase):

    # {"責務":"op 名の登録を検証する","処理":["utility_estimate_check が登録されていることを確かめる"],"引数":{},"戻り値":"なし","エラー":"登録が無い場合は失敗する"}
    def test_op_is_registered(self):
        self.assertIn("utility_estimate_check", assist_ops_issue_ae.OPS)
        self.assertIs(assist_ops_issue_ae.OPS["utility_estimate_check"], assist_ops_issue_ae.run_estimate_check)

    # {"責務":"単一の照合の結果を検証する","処理":["estimate と measured から result が返ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が一致しない場合は失敗する"}
    def test_single_comparison_returns_result(self):
        got = assist_ops_issue_ae.run_estimate_check({"estimate": 100, "measured": 105})
        self.assertEqual(got, {"result": {"difference": 5, "ratio": 1.05, "within_tolerance": True}})

    # {"責務":"記録の集計の結果を検証する","処理":["records から summary が返ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が一致しない場合は失敗する"}
    def test_records_return_summary(self):
        params = {"records": ['{"estimate": 100, "measured": 100}', '{"estimate": 100, "measured": 150}']}
        got = assist_ops_issue_ae.run_estimate_check(params)
        self.assertEqual(got, {"summary": {"count": 2, "max_abs_ratio_error": 0.5, "all_within": False}})

    # {"責務":"辞書でない要求の拒否を検証する","処理":["リストを渡した時に TypeError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_ae.run_estimate_check([1, 2])

    # {"責務":"項目の不足の拒否を検証する","処理":["measured が無い時に ValueError になり項目名が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError) as cm:
            assist_ops_issue_ae.run_estimate_check({"estimate": 100})
        self.assertIn("measured", str(cm.exception))

    # {"責務":"records が列でない時の拒否を検証する","処理":["records が文字列の時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_records_not_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_ae.run_estimate_check({"records": "abc"})

    # {"責務":"不正な記録行の拒否を検証する","処理":["壊れた行を含む records で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_bad_record_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_ae.run_estimate_check({"records": ["not json"]})

    # {"責務":"見積もりが0の時の拒否を検証する","処理":["estimate が 0 の時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_zero_estimate_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_ae.run_estimate_check({"estimate": 0, "measured": 1})


if __name__ == "__main__":
    unittest.main()
