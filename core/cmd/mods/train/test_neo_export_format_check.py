import unittest

from neo_export_format_check import ALLOWED_FORMATS, check_export_format


class CheckExportFormatTest(unittest.TestCase):
    # 正常系: 対応する 3 つの形式が通ることを確認する

    def test_each_allowed_format_is_ok(self):
        for fmt in ("gguf", "safetensors", "json"):
            with self.subTest(fmt=fmt):
                result = check_export_format(fmt)
                self.assertTrue(result["ok"])
                self.assertEqual(result["problems"], [])

    def test_allowed_list_matches_spec(self):
        self.assertEqual(ALLOWED_FORMATS, ("gguf", "safetensors", "json"))

    # 境界・値エラー: 空、大文字、空白付き、似た名前を問題にすることを確認する

    def test_empty_string_is_reported(self):
        result = check_export_format("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_uppercase_is_reported(self):
        # 大文字は別の値として扱い、完全一致で判定する
        result = check_export_format("GGUF")
        self.assertFalse(result["ok"])

    def test_surrounding_space_is_reported(self):
        result = check_export_format(" json ")
        self.assertFalse(result["ok"])

    def test_unknown_format_is_reported_with_choices(self):
        result = check_export_format("onnx")
        self.assertFalse(result["ok"])
        # 問題文に対応形式の一覧が含まれることを確認する
        self.assertIn("gguf, safetensors, json", result["problems"][0])

    def test_partial_name_is_reported(self):
        result = check_export_format("safe")
        self.assertFalse(result["ok"])

    # 型エラー: str 以外を拒否することを確認する

    def test_non_str_is_type_error(self):
        for value in (None, b"json", 1, ["json"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_export_format(value)


if __name__ == "__main__":
    unittest.main()
