"""export_plan モジュールの試験です。標準ライブラリの unittest を使います。"""

import unittest

import export_plan
from export_plan import QUANTS, SUPPORTED, plan_export


class PlanExportSupportedTest(unittest.TestCase):
    """対応する組と量子化の判定を確認する試験です。"""

    def test_safetensors_to_gguf_q4_0_is_ok(self):
        # 対応表にある組と量子化は ok になることを確認します。
        result = plan_export("safetensors", "gguf", "q4_0")
        self.assertTrue(result["ok"])
        self.assertEqual(result["reason"], "")

    def test_safetensors_to_gguf_steps_are_ordered(self):
        # 手順が 読み込み・量子化・書き出し の順になることを確認します。
        result = plan_export("safetensors", "gguf", "q8_0")
        self.assertEqual(
            result["steps"],
            ["読み込み: safetensors", "量子化: q8_0", "書き出し: gguf"],
        )

    def test_pt_to_safetensors_bf16_is_ok(self):
        # 2つ目の対応組と bf16 の組み合わせを確認します。
        result = plan_export("pt", "safetensors", "bf16")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["steps"]), 3)

    def test_safetensors_to_onnx_f16_is_ok(self):
        # 3つ目の対応組を確認します。
        result = plan_export("safetensors", "onnx", "f16")
        self.assertTrue(result["ok"])
        self.assertEqual(result["steps"][-1], "書き出し: onnx")

    def test_every_supported_pair_and_quant_is_ok(self):
        # 対応表の全ての組と量子化が ok になることを確認します。
        for (source, target), quants in SUPPORTED.items():
            for quant in quants:
                with self.subTest(source=source, target=target, quant=quant):
                    self.assertTrue(plan_export(source, target, quant)["ok"])


class PlanExportRefusalTest(unittest.TestCase):
    """対応しない組・量子化を拒否する試験です。"""

    def test_unsupported_pair_is_refused(self):
        # 対応表にない組は ok False になり、理由が付くことを確認します。
        result = plan_export("pt", "gguf", "q4_0")
        self.assertFalse(result["ok"])
        self.assertEqual(result["steps"], [])
        self.assertIn("対応表にありません", result["reason"])

    def test_unsupported_quant_for_pair_is_refused(self):
        # 組は対応していても、量子化が許可されていなければ拒否されることを確認します。
        result = plan_export("safetensors", "onnx", "q4_0")
        self.assertFalse(result["ok"])
        self.assertIn("f16", result["reason"])

    def test_none_quant_is_refused_for_supported_pair(self):
        # none は全体集合にあるが、どの組の許可にも無いため拒否されることを確認します。
        result = plan_export("pt", "safetensors", "none")
        self.assertFalse(result["ok"])

    def test_unknown_source_is_refused_without_exception(self):
        # 未知の元形式は例外ではなく拒否として返ることを確認します。
        result = plan_export("npz", "gguf", "q4_0")
        self.assertFalse(result["ok"])
        self.assertIn("未知の元形式", result["reason"])

    def test_unknown_target_is_refused_without_exception(self):
        # 未知の先形式は拒否として返ることを確認します。
        result = plan_export("safetensors", "tflite", "f16")
        self.assertFalse(result["ok"])
        self.assertIn("未知の先形式", result["reason"])

    def test_unknown_quant_is_refused_without_exception(self):
        # 未知の量子化は拒否として返ることを確認します。
        result = plan_export("safetensors", "gguf", "q2_k")
        self.assertFalse(result["ok"])
        self.assertIn("未知の量子化", result["reason"])

    def test_empty_strings_are_refused(self):
        # 空文字は未知の名前として拒否されることを確認します。
        result = plan_export("", "", "")
        self.assertFalse(result["ok"])
        self.assertEqual(result["steps"], [])

    def test_reversed_pair_is_refused(self):
        # 向きを逆にした組は対応しないことを確認します。
        result = plan_export("gguf", "safetensors", "q4_0")
        self.assertFalse(result["ok"])


class PlanExportTypeTest(unittest.TestCase):
    """引数の型の誤りを ValueError にする試験です。"""

    def test_non_string_source_raises_value_error(self):
        # 元形式が文字列でない時は ValueError になることを確認します。
        with self.assertRaises(ValueError):
            plan_export(None, "gguf", "q4_0")

    def test_non_string_target_raises_value_error(self):
        # 先形式が数値の時は ValueError になることを確認します。
        with self.assertRaises(ValueError):
            plan_export("safetensors", 1, "q4_0")

    def test_non_string_quant_raises_value_error(self):
        # 量子化がリストの時は ValueError になることを確認します。
        with self.assertRaises(ValueError):
            plan_export("safetensors", "gguf", ["q4_0"])


class ConstantsTest(unittest.TestCase):
    """対応表と量子化の定数の性質を確認する試験です。"""

    def test_quants_tuple_is_fixed(self):
        # 量子化の全体集合が仕様どおりであることを確認します。
        self.assertEqual(QUANTS, ("q4_0", "q8_0", "f16", "bf16", "none"))

    def test_supported_contains_required_pairs(self):
        # 必須の3組が対応表にあることを確認します。
        self.assertEqual(SUPPORTED[("safetensors", "gguf")], ["q4_0", "q8_0", "f16"])
        self.assertEqual(SUPPORTED[("pt", "safetensors")], ["f16", "bf16"])
        self.assertEqual(SUPPORTED[("safetensors", "onnx")], ["f16"])

    def test_plan_result_has_exact_keys(self):
        # 戻り値が ok・steps・reason の3キーだけを持つことを確認します。
        result = plan_export("safetensors", "onnx", "f16")
        self.assertEqual(set(result.keys()), {"ok", "steps", "reason"})

    def test_module_has_no_file_io_functions(self):
        # 変換や書き込みの関数を持たないことを確認します。
        for name in ("open", "convert", "write", "save"):
            self.assertFalse(hasattr(export_plan, name))


if __name__ == "__main__":
    unittest.main()
