"""issue147_standard の試験です（Issue #147 の共通基準）。

標準ライブラリの unittest だけを使い、ファイルや外部の状態には触れません。
"""

import unittest

import issue147_standard as std


# {"責務":"正しい仕様の見本を作る","処理":["必須キーを全て持つ dict を返す"],"引数":{},"戻り値":"問題のない仕様の dict","エラー":"なし"}
def _good_spec():
    return {
        "name": "sample_module",
        "inputs": ["dataset.jsonl"],
        "outputs": ["report.json"],
        "tests": 3,
        "design_doc": "docs/design/sample.md",
    }


# {"責務":"Issue #147 の共通基準を検査する関数の試験を並べる","処理":["正常な仕様、欠落、型の誤り、境界値を確かめる","純粋な結果と集計の関数を確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
class CheckSpecTest(unittest.TestCase):
    # 正しい仕様は問題なしの空リストを返すことを確かめる
    def test_good_spec_has_no_problems(self):
        self.assertEqual(std.check_spec(_good_spec()), [])

    # 必須キーが欠けると、そのキーごとに問題が出ることを確かめる
    def test_missing_keys_are_reported(self):
        spec = _good_spec()
        del spec["outputs"]
        del spec["design_doc"]
        problems = std.check_spec(spec)
        self.assertIn("outputs がありません。", problems)
        self.assertIn("design_doc がありません。", problems)
        self.assertEqual(len(problems), 2)

    # 空の dict では全ての必須キーが問題になることを確かめる
    def test_empty_dict_reports_all_required_keys(self):
        problems = std.check_spec({})
        self.assertEqual(len(problems), 5)

    # name が文字列でない時に型の問題が出ることを確かめる
    def test_name_wrong_type(self):
        spec = _good_spec()
        spec["name"] = 12
        self.assertEqual(std.check_spec(spec), ["name は文字列にしてください。"])

    # name が空白だけの時に空の問題が出ることを確かめる
    def test_name_blank_is_problem(self):
        spec = _good_spec()
        spec["name"] = "   "
        self.assertEqual(std.check_spec(spec), ["name は空にできません。"])

    # inputs がリストでない時に問題が出ることを確かめる
    def test_inputs_not_list(self):
        spec = _good_spec()
        spec["inputs"] = "dataset.jsonl"
        self.assertEqual(std.check_spec(spec), ["inputs はリストにしてください。"])

    # outputs の要素が文字列でない時に、位置付きの問題が出ることを確かめる
    def test_outputs_item_not_str_reports_index(self):
        spec = _good_spec()
        spec["outputs"] = ["ok.json", 5]
        self.assertEqual(
            std.check_spec(spec), ["outputs の 1 番目は文字列にしてください。"]
        )

    # 空のリストの inputs は問題にならないことを確かめる
    def test_empty_inputs_allowed(self):
        spec = _good_spec()
        spec["inputs"] = []
        self.assertEqual(std.check_spec(spec), [])

    # tests が 0 の時に範囲の問題が出ることを確かめる
    def test_tests_zero_is_problem(self):
        spec = _good_spec()
        spec["tests"] = 0
        self.assertEqual(std.check_spec(spec), ["tests は 1 以上にしてください。"])

    # tests が 1 の境界値は問題にならないことを確かめる
    def test_tests_one_is_ok(self):
        spec = _good_spec()
        spec["tests"] = 1
        self.assertEqual(std.check_spec(spec), [])

    # tests が bool の時は整数として扱わず、型の問題にすることを確かめる
    def test_tests_bool_is_rejected(self):
        spec = _good_spec()
        spec["tests"] = True
        self.assertEqual(std.check_spec(spec), ["tests は整数にしてください。"])

    # tests が文字列の時に型の問題が出ることを確かめる
    def test_tests_string_is_rejected(self):
        spec = _good_spec()
        spec["tests"] = "3"
        self.assertEqual(std.check_spec(spec), ["tests は整数にしてください。"])

    # design_doc が .md で終わらない時に問題が出ることを確かめる
    def test_design_doc_extension(self):
        spec = _good_spec()
        spec["design_doc"] = "docs/design/sample.txt"
        self.assertEqual(
            std.check_spec(spec), ["design_doc は .md で終わるパスにしてください。"]
        )

    # 非 dict の仕様は TypeError になり、例外にしないと問題として返らないことを確かめる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            std.check_spec(["name"])

    # 純粋な結果は True になることを確かめる
    def test_pure_result_true(self):
        self.assertTrue(std.is_pure_result({"value": 1, "items": [1, 2]}))

    # side_effect のキーがあると純粋ではないと判定されることを確かめる
    def test_side_effect_key_is_impure(self):
        self.assertFalse(std.is_pure_result({"value": 1, "side_effect": "write"}))

    # 値に関数があると純粋ではないと判定されることを確かめる
    def test_callable_value_is_impure(self):
        self.assertFalse(std.is_pure_result({"value": len}))

    # dict でない結果は純粋ではないと判定されることを確かめる
    def test_non_dict_result_is_impure(self):
        self.assertFalse(std.is_pure_result([1, 2]))

    # summarize_specs が件数と問題の一覧を正しく返すことを確かめる
    def test_summarize_counts_and_problems(self):
        bad = _good_spec()
        bad["name"] = "bad_module"
        bad["tests"] = 0
        summary = std.summarize_specs([_good_spec(), bad])
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["ok"], 1)
        self.assertEqual(
            summary["problems"],
            {"bad_module": ["tests は 1 以上にしてください。"]},
        )

    # 空のリストでは全て 0 件の集計になることを確かめる
    def test_summarize_empty_list(self):
        self.assertEqual(
            std.summarize_specs([]), {"total": 0, "ok": 0, "problems": {}}
        )

    # 名前が無効な仕様は番号付きの見出しで区別されることを確かめる
    def test_summarize_unnamed_spec_label(self):
        spec = _good_spec()
        spec["name"] = ""
        summary = std.summarize_specs([spec])
        self.assertIn("(無名 #0)", summary["problems"])

    # リスト以外を渡すと TypeError になることを確かめる
    def test_summarize_non_list_raises(self):
        with self.assertRaises(TypeError):
            std.summarize_specs({"name": "x"})


if __name__ == "__main__":
    unittest.main()
