import unittest

from neo_file_ext_check import file_ext_check


class FileExtCheckTest(unittest.TestCase):
    # 正常系: 対応する3種の拡張子を判定することを確認する

    def test_supported_extensions_are_ok(self):
        for name in ("model.safetensors", "config.json", "weights.gguf"):
            result = file_ext_check(name)
            self.assertTrue(result["ok"], name)
            self.assertEqual(result["problems"], [])

    def test_extension_is_case_insensitive(self):
        result = file_ext_check("MODEL.GGUF")
        self.assertTrue(result["ok"])
        self.assertEqual(result["ext"], ".gguf")

    # 境界値: パスの扱いと拡張子なしの名前を確認する

    def test_uses_last_dot_in_path(self):
        result = file_ext_check("out/run.v2/model.json")
        self.assertEqual(result["ext"], ".json")
        self.assertTrue(result["ok"])

    def test_missing_extension_is_reported(self):
        result = file_ext_check("checkpoint")
        self.assertFalse(result["ok"])
        self.assertEqual(result["ext"], "")
        self.assertIn("拡張子がありません", result["problems"][0])

    def test_unsupported_and_empty_names_are_reported(self):
        result = file_ext_check("notes.txt")
        self.assertFalse(result["ok"])
        self.assertIn(".txt", result["problems"][0])
        self.assertIn("空", file_ext_check("  ")["problems"][0])

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            file_ext_check(None)
        with self.assertRaises(TypeError):
            file_ext_check(b"model.json")


if __name__ == "__main__":
    unittest.main()
