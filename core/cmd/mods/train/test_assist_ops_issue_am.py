# assist_ops_issue_am の試験。契約検査の op（utility_contract_check）の入口を、標準ライブラリの unittest で確かめる。
# {"責務":"OPS の登録と run_contract_check の入出力・例外を試験する",
#  "処理":["op 名が登録されていることを確かめる","正しい要求が result を返すことを確かめる","要求の型や項目の誤りが例外になることを確かめる"],
#  "引数":{},
#  "戻り値":"unittest の結果",
#  "副作用":"なし",
#  "エラー":"試験の失敗は unittest が報告する"}
import unittest

import assist_ops_issue_am as op


# 正しい成果物メタ情報の見本
_META = {
    "format": "onnx",
    "params": 5,
    "dtype": "int8",
    "sha256": "0" * 64,
    "license": "mit",
}

# 正しいレシピの見本
_RECIPE = {
    "task": "embedding",
    "dataset": {"name": "d", "license": "mit"},
    "model": {"base": "b"},
    "steps": 1,
}


# {"責務":"op の登録と run_contract_check の振る舞いを試験する",
#  "処理":["登録名を確かめる","正常系と異常系の例外を確かめる"],
#  "引数":{},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"試験の失敗は assert が報告する"}
class AssistOpsIssueAmTest(unittest.TestCase):

    # op 名 utility_contract_check が登録されていることを確かめる
    def test_op_is_registered(self):
        self.assertIs(op.OPS["utility_contract_check"], op.run_contract_check)

    # 正しい要求が result に ok 真で返ることを確かめる
    def test_good_request_returns_ok(self):
        out = op.run_contract_check({"meta": dict(_META), "recipe": dict(_RECIPE)})
        self.assertEqual(out, {"result": {"ok": True, "problems": []}})

    # 誤った meta は ok 偽と問題一覧で返ることを確かめる
    def test_bad_meta_returns_problems(self):
        out = op.run_contract_check({"meta": {}, "recipe": dict(_RECIPE)})
        self.assertFalse(out["result"]["ok"])
        self.assertEqual(len(out["result"]["problems"]), 5)

    # params が辞書でない時は TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            op.run_contract_check([1, 2])

    # meta が無い時は ValueError（日本語）になることを確かめる
    def test_missing_meta_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            op.run_contract_check({"recipe": dict(_RECIPE)})
        self.assertIn("meta", str(ctx.exception))

    # recipe が無い時は ValueError（日本語）になることを確かめる
    def test_missing_recipe_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            op.run_contract_check({"meta": dict(_META)})
        self.assertIn("recipe", str(ctx.exception))

    # meta が辞書でない時は契約モジュールの ValueError がそのまま出ることを確かめる
    def test_non_dict_meta_raises_value_error(self):
        with self.assertRaises(ValueError):
            op.run_contract_check({"meta": "x", "recipe": dict(_RECIPE)})


if __name__ == "__main__":
    unittest.main()
