"""assist_ops_issue_ak.py の単体試験です。"""

import unittest

import assist_ops_issue_ak


# {"責務":"試験で使う要求の例を作る","処理":["二つの手法と一つの接続を持つ要求を返す"],"引数":{},"戻り値":"要求の辞書","副作用":"なし","エラー":"なし"}
def _sample_params():
    return {
        "providers": [
            {"name": "tokenizer", "contract": {"inputs": {"text": "text"}, "outputs": {"tokens": "tokens"}}},
            {"name": "scorer", "contract": {"inputs": {"tokens": "tokens"}, "outputs": {"score": "score"}}},
        ],
        "flow": [{"from": "tokenizer", "from_port": "tokens", "to": "scorer", "to_port": "tokens"}],
    }


class AssistOpsIssueAkTest(unittest.TestCase):

    # {"責務":"op 名の登録を検証する","処理":["utility_registry_check が run_registry_check に対応づいていることを確かめる"],"引数":{},"戻り値":"なし","エラー":"登録が無い場合は失敗する"}
    def test_op_is_registered(self):
        self.assertIs(assist_ops_issue_ak.OPS["utility_registry_check"], assist_ops_issue_ak.run_registry_check)

    # {"責務":"正しい接続の結果を検証する","処理":["正しい要求で result の ok が True になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が違う場合は失敗する"}
    def test_valid_flow_returns_ok_result(self):
        got = assist_ops_issue_ak.run_registry_check(_sample_params())
        self.assertEqual(got, {"result": {"ok": True, "problems": []}})

    # {"責務":"型が違う接続の問題の報告を検証する","処理":["受け手の入力を text にすると problems に理由が入ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"問題が報告されない場合は失敗する"}
    def test_mismatched_flow_reports_problem(self):
        params = _sample_params()
        params["flow"] = [{"from": "tokenizer", "from_port": "tokens", "to": "tokenizer", "to_port": "text"}]
        got = assist_ops_issue_ak.run_registry_check(params)
        self.assertFalse(got["result"]["ok"])
        self.assertEqual(len(got["result"]["problems"]), 1)

    # {"責務":"辞書でない要求の拒否を検証する","処理":["リストを渡した時に TypeError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_ak.run_registry_check([1, 2])

    # {"責務":"項目の不足の拒否を検証する","処理":["flow が無い要求で ValueError になり、項目名が含まれることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_missing_flow_raises_value_error(self):
        params = _sample_params()
        del params["flow"]
        with self.assertRaises(ValueError) as cm:
            assist_ops_issue_ak.run_registry_check(params)
        self.assertIn("flow", str(cm.exception))

    # {"責務":"providers が列でない時の拒否を検証する","処理":["providers に辞書を渡すと ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_providers_not_list_raises_value_error(self):
        params = _sample_params()
        params["providers"] = {"name": "tokenizer"}
        with self.assertRaises(ValueError):
            assist_ops_issue_ak.run_registry_check(params)

    # {"責務":"providers の要素の項目不足の拒否を検証する","処理":["contract の無い手法で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_provider_missing_contract_raises_value_error(self):
        params = _sample_params()
        params["providers"] = [{"name": "tokenizer"}]
        with self.assertRaises(ValueError):
            assist_ops_issue_ak.run_registry_check(params)

    # {"責務":"不正な型の契約の拒否を検証する","処理":["未知の型を含む契約で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_invalid_type_in_contract_raises_value_error(self):
        params = _sample_params()
        params["providers"] = [{"name": "bad", "contract": {"inputs": {}, "outputs": {"x": "json"}}}]
        with self.assertRaises(ValueError):
            assist_ops_issue_ak.run_registry_check(params)


if __name__ == "__main__":
    unittest.main()
