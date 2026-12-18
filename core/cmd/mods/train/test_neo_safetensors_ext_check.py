import unittest

from neo_safetensors_ext_check import safetensors_ext_check


class SafetensorsExtCheckTest(unittest.TestCase):
    # 正常系: .safetensors で終わる名前が合格することを確認する

    def test_plain_file_is_ok(self):
        self.assertEqual(safetensors_ext_check("model.safetensors"), {"ok": True, "problems": []})

    def test_multi_dot_name_is_ok(self):
        self.assertTrue(safetensors_ext_check("model-00001-of-00002.safetensors")["ok"])

    def test_path_with_directory_is_ok(self):
        self.assertTrue(safetensors_ext_check("weights/model.safetensors")["ok"])

    def test_name_with_safetensors_in_middle_is_ok(self):
        self.assertTrue(safetensors_ext_check("safetensors.model.safetensors")["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(safetensors_ext_check("a.safetensors")["problems"], [])

    def test_long_name_is_ok(self):
        self.assertTrue(safetensors_ext_check("x" * 100 + ".safetensors")["ok"])

    def test_result_is_dict(self):
        self.assertIsInstance(safetensors_ext_check("a.safetensors"), dict)

    def test_same_input_gives_same_output(self):
        self.assertEqual(safetensors_ext_check("a.safetensors"), safetensors_ext_check("a.safetensors"))

    # 異常系: 別の拡張子と型違いを確認する

    def test_gguf_is_rejected(self):
        result = safetensors_ext_check("model.gguf")
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    def test_bin_is_rejected(self):
        self.assertFalse(safetensors_ext_check("pytorch_model.bin")["ok"])

    def test_uppercase_extension_is_rejected(self):
        self.assertFalse(safetensors_ext_check("model.SAFETENSORS")["ok"])

    def test_trailing_space_is_rejected(self):
        self.assertFalse(safetensors_ext_check("model.safetensors ")["ok"])

    def test_extension_in_middle_is_rejected(self):
        self.assertFalse(safetensors_ext_check("model.safetensors.bak")["ok"])

    def test_empty_name_is_rejected(self):
        self.assertFalse(safetensors_ext_check("")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            safetensors_ext_check(1)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            safetensors_ext_check(None)


if __name__ == "__main__":
    unittest.main()
