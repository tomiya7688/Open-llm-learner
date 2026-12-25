"""Issue #168 の assist 操作 (assist_ops_issue_k) の試験。

実行: cd core/cmd/mods/train && python3 -m unittest test_assist_ops_issue_k -q
"""

import unittest

from assist_ops_issue_k import OPS, run_apply_rules, run_local_next


# {"責務":"assist 操作の試験をまとめる","処理":["OPS の登録・入力検査・結果の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class AssistOpsIssueKTest(unittest.TestCase):
    # {"責務":"OPS に2つの操作名が登録されていることを確かめる","処理":["キーの集合を比べる","値が呼び出し可能か見る"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_ops_registry_contents(self):
        self.assertEqual(set(OPS), {"utility_apply_rules", "utility_local_next"})
        self.assertIs(OPS["utility_apply_rules"], run_apply_rules)
        self.assertIs(OPS["utility_local_next"], run_local_next)

    # {"責務":"apply_rules 操作が置換結果を返すことを確かめる","処理":["tokens と rules を渡す","返り値の tokens を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_apply_rules_returns_replaced_tokens(self):
        result = run_apply_rules({"tokens": ["a", "b"], "rules": [["a", "z"]]})
        self.assertEqual(result, {"tokens": ["z", "b"]})

    # {"責務":"local_next 操作が既定半径1で次語を返すことを確かめる","処理":["radius を省略して呼ぶ","next の値を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_local_next_default_radius(self):
        result = run_local_next({"tokens": ["a", "b", "a", "c", "a", "b"], "token": "a"})
        self.assertEqual(result, {"next": "b"})

    # {"責務":"local_next 操作で半径を指定できることを確かめる","処理":["radius=2 を渡して次語を求める"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_local_next_explicit_radius(self):
        result = run_local_next({"tokens": ["a", "x", "y", "y"], "token": "a", "radius": 2})
        self.assertEqual(result, {"next": "x"})

    # {"責務":"辞書にないトークンで next が None になることを確かめる","処理":["未登録の token を渡す"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_local_next_absent_token_gives_none(self):
        self.assertEqual(run_local_next({"tokens": ["a", "b"], "token": "q"}), {"next": None})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["リストを渡す","両操作で例外型を見る"],"引数":{},"戻り値":"なし","エラー":"TypeError が出なければ AssertionError"}
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            run_apply_rules(["tokens"])
        with self.assertRaises(TypeError):
            run_local_next(None)

    # {"責務":"必須キーが欠けた時に日本語の ValueError になることを確かめる","処理":["tokens を抜いて渡す","メッセージにキー名が含まれるか見る"],"引数":{},"戻り値":"なし","エラー":"例外が出ない、または内容が違えば AssertionError"}
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_apply_rules({"rules": []})
        self.assertIn("tokens", str(ctx.exception))

    # {"責務":"local_next で token 欠落時に ValueError になることを確かめる","処理":["token を抜いて渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_local_next_missing_token_raises(self):
        with self.assertRaises(ValueError):
            run_local_next({"tokens": ["a"]})

    # {"責務":"radius が不正な時に ValueError になることを確かめる","処理":["radius に 0 を渡す"],"引数":{},"戻り値":"なし","エラー":"ValueError が出なければ AssertionError"}
    def test_invalid_radius_raises(self):
        with self.assertRaises(ValueError):
            run_local_next({"tokens": ["a"], "token": "a", "radius": 0})


if __name__ == "__main__":
    unittest.main()
