import unittest

from neo_image_ext_check_u8742 import neo_image_ext_check_u8742


class NeoImageExtCheckU8742Test(unittest.TestCase):
    # 正常系: 対応形式を大小を区別せず確認する

    def test_supported_extensions_are_ok(self):
        for ext in ("png", "jpg", "jpeg", "webp", "gif", "PNG", "Jpeg"):
            self.assertEqual(neo_image_ext_check_u8742(ext), {"ok": True, "problems": []})

    # 拒否系: 未対応形式と型違いを確認する

    def test_unsupported_extension_reports_problem(self):
        self.assertEqual(
            neo_image_ext_check_u8742("bmp"),
            {"ok": False, "problems": ["未対応の画像形式"]},
        )
        self.assertEqual(
            neo_image_ext_check_u8742(""),
            {"ok": False, "problems": ["未対応の画像形式"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_image_ext_check_u8742(None)


if __name__ == "__main__":
    unittest.main()
