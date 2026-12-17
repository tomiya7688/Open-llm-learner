import unittest

from neo_export_target_check import export_target_check


class ExportTargetCheckTest(unittest.TestCase):
    # 正常系: 対応済みの書き出し先が ok になることを確認する

    def test_ollama_is_ok(self):
        self.assertEqual(export_target_check("ollama"), {"ok": True, "problems": []})

    def test_openai_is_ok(self):
        self.assertTrue(export_target_check("openai")["ok"])

    def test_gguf_is_ok(self):
        self.assertTrue(export_target_check("gguf")["ok"])

    def test_strata_is_ok(self):
        self.assertTrue(export_target_check("strata")["ok"])

    def test_unknown_target_is_not_ok(self):
        self.assertFalse(export_target_check("onnx")["ok"])

    def test_problem_message_for_unknown(self):
        self.assertEqual(export_target_check("onnx")["problems"], ["未対応の書き出し先"])

    def test_uppercase_is_not_ok(self):
        self.assertFalse(export_target_check("OLLAMA")["ok"])

    def test_empty_string_is_not_ok(self):
        self.assertEqual(export_target_check(""), {"ok": False, "problems": ["未対応の書き出し先"]})

    # 拒否系: 型違いを TypeError で確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(["ollama"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(b"ollama")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(1.0)

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check({"target": "ollama"})

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_target_check(("ollama",))


if __name__ == "__main__":
    unittest.main()
