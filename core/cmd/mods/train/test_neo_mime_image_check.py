import unittest

from neo_mime_image_check import mime_image_check


class MimeImageCheckTest(unittest.TestCase):
    # 正常系: 対応する三つの画像種別を確認する

    def test_png_is_ok(self):
        self.assertEqual(mime_image_check("image/png"), {"ok": True, "problems": []})

    def test_jpeg_is_ok(self):
        self.assertEqual(mime_image_check("image/jpeg"), {"ok": True, "problems": []})

    def test_webp_is_ok(self):
        self.assertEqual(mime_image_check("image/webp"), {"ok": True, "problems": []})

    def test_result_has_empty_problems_list(self):
        self.assertEqual(mime_image_check("image/webp")["problems"], [])

    # 拒否系: 未対応の種別と型違いを確認する

    def test_gif_is_rejected(self):
        result = mime_image_check("image/gif")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像の種別が未対応"])

    def test_text_is_rejected(self):
        self.assertFalse(mime_image_check("text/plain")["ok"])

    def test_uppercase_is_rejected(self):
        self.assertFalse(mime_image_check("image/PNG")["ok"])

    def test_empty_string_is_rejected(self):
        self.assertFalse(mime_image_check("")["ok"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            mime_image_check(None)

    def test_rejects_bytes_and_int(self):
        with self.assertRaises(TypeError):
            mime_image_check(b"image/png")
        with self.assertRaises(TypeError):
            mime_image_check(1)


    def test_png_result_keys(self):
        self.assertEqual(set(mime_image_check("image/png").keys()), {"ok", "problems"})

    def test_jpeg_result_keys(self):
        self.assertEqual(set(mime_image_check("image/jpeg").keys()), {"ok", "problems"})

    def test_png_problems_empty(self):
        self.assertEqual(mime_image_check("image/png")["problems"], [])

    def test_jpeg_problems_empty(self):
        self.assertEqual(mime_image_check("image/jpeg")["problems"], [])

    def test_svg_is_rejected(self):
        self.assertFalse(mime_image_check("image/svg+xml")["ok"])

    def test_jpg_alias_is_rejected(self):
        self.assertFalse(mime_image_check("image/jpg")["ok"])

    def test_leading_space_is_rejected(self):
        self.assertFalse(mime_image_check(" image/png")["ok"])

    def test_problem_text_for_unknown(self):
        self.assertEqual(mime_image_check("video/mp4")["problems"], ["画像の種別が未対応"])

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            mime_image_check(1.0)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            mime_image_check(["image/png"])


if __name__ == "__main__":
    unittest.main()
