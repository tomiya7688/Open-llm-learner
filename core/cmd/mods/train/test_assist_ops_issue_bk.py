# assist_ops_issue_bk の試験（Issue #67）。op の入口が要求を正しく受け、結果をまとめることを確かめる。
import unittest

import assist_ops_issue_bk


# {"責務":{"AssistOpsIssueBkTest":"run_pt_safe_check と OPS の振る舞いを試験する"},
#  "処理":["正常な要求で二つの結果が返ることを確かめる","要求の形の誤りが TypeError や ValueError になることを確かめる","OPS に op 名が登録されていることを確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を報告する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗した時は unittest が報告する"}
class AssistOpsIssueBkTest(unittest.TestCase):

    # {"責務":{"test_ok_request_returns_both_results":"正常な要求で ops_result と zip_result が返ることを確かめる"},
    #  "処理":["安全な ops と正しい names を渡す","二つのキーの中身を確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_ok_request_returns_both_results(self):
        params = {
            "ops": [{"op": "PROTO", "arg": "2"}],
            "names": ["archive/data.pkl", "archive/version"],
        }
        result = assist_ops_issue_bk.run_pt_safe_check(params)
        self.assertTrue(result["ops_result"]["safe"])
        self.assertTrue(result["zip_result"]["ok"])

    # {"責務":{"test_unsafe_ops_are_reported":"危険な命令が ops_result に出ることを確かめる"},
    #  "処理":["REDUCE を含む ops を渡す","ops_result の safe が false か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_unsafe_ops_are_reported(self):
        params = {"ops": [{"op": "REDUCE", "arg": None}], "names": ["archive/data.pkl", "archive/version"]}
        result = assist_ops_issue_bk.run_pt_safe_check(params)
        self.assertFalse(result["ops_result"]["safe"])

    # {"責務":{"test_bad_zip_is_reported":"不正な zip の名前が zip_result に出ることを確かめる"},
    #  "処理":["data.pkl を抜いた names を渡す","zip_result の ok が false か確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_bad_zip_is_reported(self):
        params = {"ops": [], "names": ["archive/version"]}
        result = assist_ops_issue_bk.run_pt_safe_check(params)
        self.assertFalse(result["zip_result"]["ok"])

    # {"責務":{"test_params_not_dict_is_type_error":"要求が dict でない時に TypeError になることを確かめる"},
    #  "処理":["list と文字列を渡す","TypeError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_params_not_dict_is_type_error(self):
        for bad in ([], "ops"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    assist_ops_issue_bk.run_pt_safe_check(bad)

    # {"責務":{"test_missing_ops_is_value_error":"ops が無い時に日本語の ValueError になることを確かめる"},
    #  "処理":["names だけの要求を渡す","ValueError になり、メッセージに ops が入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_missing_ops_is_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bk.run_pt_safe_check({"names": []})
        self.assertIn("ops", str(ctx.exception))

    # {"責務":{"test_missing_names_is_value_error":"names が無い時に日本語の ValueError になることを確かめる"},
    #  "処理":["ops だけの要求を渡す","ValueError になり、メッセージに names が入るか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_missing_names_is_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bk.run_pt_safe_check({"ops": []})
        self.assertIn("names", str(ctx.exception))

    # {"責務":{"test_bad_inner_type_propagates_value_error":"ops の型の誤りが pt_safe_rules からの ValueError として返ることを確かめる"},
    #  "処理":["ops に文字列を渡す","ValueError になるか確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_bad_inner_type_propagates_value_error(self):
        params = {"ops": "GLOBAL", "names": []}
        with self.assertRaises(ValueError):
            assist_ops_issue_bk.run_pt_safe_check(params)

    # {"責務":{"test_ops_table_has_utility_name":"OPS に utility_pt_safe_check の op 名が登録されていることを確かめる"},
    #  "処理":["OPS のキーを確かめる","値が run_pt_safe_check であることを確かめる"],
    #  "引数":{"self":"試験の対象"},
    #  "戻り値":"なし",
    #  "副作用":"なし",
    #  "エラー":"判定が違えば AssertionError"}
    def test_ops_table_has_utility_name(self):
        self.assertIn("utility_pt_safe_check", assist_ops_issue_bk.OPS)
        self.assertIs(assist_ops_issue_bk.OPS["utility_pt_safe_check"], assist_ops_issue_bk.run_pt_safe_check)


if __name__ == "__main__":
    unittest.main()
