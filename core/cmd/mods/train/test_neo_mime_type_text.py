import unittest

from neo_mime_type_text import mime_type_for_extension


class MimeTypeForExtensionTest(unittest.TestCase):
    # 正常系: 対応表の各拡張子が仕様どおりの種別になることを確認する

    def test_text_like_extensions(self):
        self.assertEqual(mime_type_for_extension("json"), "application/json")
        self.assertEqual(mime_type_for_extension("txt"), "text/plain")
        self.assertEqual(mime_type_for_extension("md"), "text/markdown")
        self.assertEqual(mime_type_for_extension("csv"), "text/csv")

    def test_image_extensions_and_jpeg_alias(self):
        self.assertEqual(mime_type_for_extension("png"), "image/png")
        self.assertEqual(mime_type_for_extension("jpg"), "image/jpeg")
        self.assertEqual(mime_type_for_extension("jpeg"), "image/jpeg")

    def test_model_weight_extensions_are_binary(self):
        self.assertEqual(mime_type_for_extension("gguf"), "application/octet-stream")
        self.assertEqual(mime_type_for_extension("safetensors"), "application/octet-stream")

    # 境界値: 先頭の . の有無と大文字小文字の扱いを確認する

    def test_leading_dot_is_optional(self):
        self.assertEqual(mime_type_for_extension(".json"), mime_type_for_extension("json"))
        self.assertEqual(mime_type_for_extension(".png"), "image/png")

    def test_case_is_ignored(self):
        self.assertEqual(mime_type_for_extension("JSON"), "application/json")
        self.assertEqual(mime_type_for_extension(".Jpeg"), "image/jpeg")

    def test_uppercase_model_extension_is_binary(self):
        # 大文字の重みファイル拡張子も、同じく octet-stream になる
        self.assertEqual(mime_type_for_extension(".GGUF"), "application/octet-stream")

    def test_unknown_and_empty_fall_back_to_octet_stream(self):
        # 未知・空・「.」だけ・二重の . は、どれも既定値になる
        for ext in ["exe", "", ".", "..json"]:
            with self.subTest(ext=ext):
                self.assertEqual(mime_type_for_extension(ext), "application/octet-stream")

    # 型エラー: str 以外は TypeError にする

    def test_rejects_non_string(self):
        for bad in [None, 1, b"json", ["json"]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    mime_type_for_extension(bad)


if __name__ == "__main__":
    unittest.main()
