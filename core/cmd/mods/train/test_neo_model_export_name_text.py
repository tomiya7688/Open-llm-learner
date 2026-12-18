import unittest

from neo_model_export_name_text import neo_model_export_name_text


class NeoModelExportNameTextTest(unittest.TestCase):
    # 正常系: 形式ごとの接尾辞を確かめる

    def test_gguf(self):
        self.assertEqual(neo_model_export_name_text("tiny", "gguf"), "tiny.gguf")

    def test_ollama(self):
        self.assertEqual(neo_model_export_name_text("tiny", "ollama"), "tiny.ollama")

    def test_openai(self):
        self.assertEqual(neo_model_export_name_text("tiny", "openai"), "tiny.openai")

    # 境界: 前後の空白を取り除く

    def test_strips_surrounding_spaces(self):
        self.assertEqual(neo_model_export_name_text("  tiny  ", "gguf"), "tiny.gguf")

    def test_keeps_inner_text(self):
        self.assertEqual(neo_model_export_name_text("my model", "gguf"), "my model.gguf")

    # 異常系: 値の範囲

    def test_value_error_for_empty_name(self):
        with self.assertRaises(ValueError):
            neo_model_export_name_text("", "gguf")

    def test_value_error_for_blank_name(self):
        with self.assertRaises(ValueError):
            neo_model_export_name_text("   ", "gguf")

    def test_value_error_for_unknown_format(self):
        with self.assertRaises(ValueError):
            neo_model_export_name_text("tiny", "safetensors")

    # 型エラー

    def test_type_error_for_name(self):
        with self.assertRaises(TypeError):
            neo_model_export_name_text(None, "gguf")

    def test_type_error_for_fmt(self):
        with self.assertRaises(TypeError):
            neo_model_export_name_text("tiny", 1)
