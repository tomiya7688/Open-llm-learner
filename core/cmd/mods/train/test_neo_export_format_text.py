import unittest

from neo_export_format_text import neo_export_format_text


# 正常系と異常系の試験をまとめる
class NeoExportFormatTextTest(unittest.TestCase):
    # gguf は「GGUF」になる
    def test_gguf(self):
        self.assertEqual(neo_export_format_text("gguf"), "GGUF")

    # safetensors は「SafeTensors」になる
    def test_safetensors(self):
        self.assertEqual(neo_export_format_text("safetensors"), "SafeTensors")

    # ollama は「Ollama 登録」になる
    def test_ollama(self):
        self.assertEqual(neo_export_format_text("ollama"), "Ollama 登録")

    # 返り値は文字列である
    def test_result_is_str(self):
        self.assertIsInstance(neo_export_format_text("gguf"), str)

    # 同じ入力は同じ結果になる
    def test_repeatable(self):
        self.assertEqual(neo_export_format_text("ollama"), neo_export_format_text("ollama"))

    # 三形式は互いに異なる表示名になる
    def test_names_are_distinct(self):
        names = {neo_export_format_text(f) for f in ("gguf", "safetensors", "ollama")}
        self.assertEqual(len(names), 3)

    # 戻り値は空でない
    def test_result_not_empty(self):
        self.assertTrue(neo_export_format_text("gguf"))

    # safetensors の表示名は「SafeTensors」の綴りを保つ
    def test_safetensors_spelling(self):
        self.assertNotEqual(neo_export_format_text("safetensors"), "Safetensors")

    # 大文字の GGUF は対応外として ValueError
    def test_upper_case_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_format_text("GGUF")

    # 空文字列は ValueError
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_format_text("")

    # 未知の形式は ValueError
    def test_unknown_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_format_text("onnx")

    # 前後に空白がある形式名は ValueError
    def test_whitespace_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_format_text(" gguf")

    # 形式名が None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_format_text(None)

    # 形式名が int なら TypeError
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_format_text(1)

    # 形式名が bytes なら TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_format_text(b"gguf")

    # 形式名が list なら TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_export_format_text(["gguf"])

    # 末尾の改行付きの形式名は ValueError
    def test_trailing_newline_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_export_format_text("ollama\n")


if __name__ == "__main__":
    unittest.main()
