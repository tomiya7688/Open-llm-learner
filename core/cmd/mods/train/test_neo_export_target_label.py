import unittest

from neo_export_target_label import neo_export_target_label


class NeoExportTargetLabelTest(unittest.TestCase):
    # 正常系: 4 つの識別子がそれぞれの表示名になることを確認する

    def test_maps_each_target_to_label(self):
        self.assertEqual(neo_export_target_label("ollama"), "Ollama")
        self.assertEqual(neo_export_target_label("openai"), "OpenAI 互換")
        self.assertEqual(neo_export_target_label("gguf"), "GGUF")
        self.assertEqual(neo_export_target_label("strata"), "Strata")

    # 範囲境界: 対応表に無い識別子は ValueError になることを確認する

    def test_rejects_unknown_target_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_target_label("OLLAMA")
        with self.assertRaises(ValueError):
            neo_export_target_label("")
        with self.assertRaises(ValueError):
            neo_export_target_label("onnx")

    # 型エラー: str 以外（bool を含む）は TypeError になることを確認する

    def test_rejects_non_str_with_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_target_label(None)
        with self.assertRaises(TypeError):
            neo_export_target_label(True)
        with self.assertRaises(TypeError):
            neo_export_target_label(1)


if __name__ == "__main__":
    unittest.main()
