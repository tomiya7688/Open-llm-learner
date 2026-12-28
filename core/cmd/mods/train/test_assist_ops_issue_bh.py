"""assist_ops_issue_bh モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

from assist_ops_issue_bh import OPS, run_export_plan


class RunExportPlanTest(unittest.TestCase):
    """run_export_plan の戻り値と例外を確認する試験です。"""

    def test_supported_request_returns_plan(self):
        # 対応する依頼が plan キーの下に ok True の計画を返すことを確認します。
        result = run_export_plan(
            {"source": "safetensors", "target": "gguf", "quant": "q4_0"}
        )
        self.assertTrue(result["plan"]["ok"])
        self.assertEqual(len(result["plan"]["steps"]), 3)

    def test_unsupported_request_returns_refusal(self):
        # 対応しない依頼が拒否の計画を返し、例外にならないことを確認します。
        result = run_export_plan(
            {"source": "pt", "target": "onnx", "quant": "f16"}
        )
        self.assertFalse(result["plan"]["ok"])
        self.assertIn("reason", result["plan"])

    def test_result_has_only_plan_key(self):
        # 戻り値が plan キーだけを持つことを確認します。
        result = run_export_plan(
            {"source": "pt", "target": "safetensors", "quant": "bf16"}
        )
        self.assertEqual(list(result.keys()), ["plan"])

    def test_extra_keys_are_ignored(self):
        # 余分な項目があっても必要な3項目で判定されることを確認します。
        result = run_export_plan(
            {"source": "safetensors", "target": "onnx", "quant": "f16", "memo": 1}
        )
        self.assertTrue(result["plan"]["ok"])

    def test_params_not_dict_raises_type_error(self):
        # params が dict でない時は TypeError になることを確認します。
        with self.assertRaises(TypeError):
            run_export_plan(["safetensors", "gguf", "q4_0"])

    def test_params_none_raises_type_error(self):
        # params が None の時も TypeError になることを確認します。
        with self.assertRaises(TypeError):
            run_export_plan(None)

    def test_missing_key_raises_value_error_in_japanese(self):
        # 必須キーが無い時は日本語の ValueError になり、欠けた名前が示されることを確認します。
        with self.assertRaises(ValueError) as ctx:
            run_export_plan({"source": "safetensors", "target": "gguf"})
        self.assertIn("必須の項目がありません", str(ctx.exception))
        self.assertIn("quant", str(ctx.exception))

    def test_all_keys_missing_lists_all_names(self):
        # 3項目とも無い時は全ての項目名が例外文に含まれることを確認します。
        with self.assertRaises(ValueError) as ctx:
            run_export_plan({})
        message = str(ctx.exception)
        for key in ("source", "target", "quant"):
            self.assertIn(key, message)

    def test_non_string_value_propagates_value_error(self):
        # 値が文字列でない時は plan_export の ValueError がそのまま出ることを確認します。
        with self.assertRaises(ValueError):
            run_export_plan({"source": 1, "target": "gguf", "quant": "q4_0"})


class OpsRegistryTest(unittest.TestCase):
    """操作の登録辞書を確認する試験です。"""

    def test_ops_registers_utility_export_plan(self):
        # 操作名 utility_export_plan が run_export_plan に対応することを確認します。
        self.assertEqual(set(OPS.keys()), {"utility_export_plan"})
        self.assertIs(OPS["utility_export_plan"], run_export_plan)


if __name__ == "__main__":
    unittest.main()
