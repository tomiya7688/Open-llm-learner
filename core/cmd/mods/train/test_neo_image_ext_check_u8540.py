import unittest

from neo_image_ext_check_u8540 import image_ext_check


class TestImageExtCheckU8540(unittest.TestCase):
    # 正常系: 対応形式は ok、先頭の . や大文字も対応形式として扱う
    def test_png(self):
        self.assertEqual(image_ext_check("png"), {"ok": True, "problems": []})

    def test_jpg(self):
        self.assertEqual(image_ext_check("jpg"), {"ok": True, "problems": []})

    def test_jpeg(self):
        self.assertEqual(image_ext_check("jpeg"), {"ok": True, "problems": []})

    def test_webp(self):
        self.assertEqual(image_ext_check("webp"), {"ok": True, "problems": []})

    def test_leading_dot(self):
        self.assertTrue(image_ext_check(".png")["ok"])

    def test_uppercase(self):
        self.assertTrue(image_ext_check("JPG")["ok"])

    def test_mixed_case_with_dot(self):
        self.assertTrue(image_ext_check(".WebP")["ok"])

    def test_result_has_keys(self):
        self.assertEqual(set(image_ext_check("png").keys()), {"ok", "problems"})

    # 異常系: 型違い・未対応形式
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            image_ext_check(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            image_ext_check(1)

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            image_ext_check(b"png")

    def test_gif_is_not_ok(self):
        result = image_ext_check("gif")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["未対応の画像形式"])

    def test_pdf_is_not_ok(self):
        self.assertFalse(image_ext_check("pdf")["ok"])

    def test_empty_is_not_ok(self):
        self.assertFalse(image_ext_check("")["ok"])

    def test_double_dot_is_not_ok(self):
        self.assertFalse(image_ext_check("..png")["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(image_ext_check(" png")["ok"])


if __name__ == "__main__":
    unittest.main()
