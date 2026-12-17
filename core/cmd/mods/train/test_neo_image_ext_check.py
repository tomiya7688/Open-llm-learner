import unittest

from neo_image_ext_check import image_ext_check


class ImageExtCheckTest(unittest.TestCase):
    # 正常系: 許可された拡張子と正規化を確認する

    def test_allowed_ext_with_and_without_dot(self):
        self.assertEqual(image_ext_check("png"), {"ok": True, "problems": [], "ext": "png"})
        self.assertEqual(image_ext_check(".webp"), {"ok": True, "problems": [], "ext": "webp"})

    def test_jpg_and_jpeg_are_both_accepted(self):
        self.assertTrue(image_ext_check(".jpg")["ok"])
        self.assertTrue(image_ext_check("jpeg")["ok"])

    def test_case_is_normalized(self):
        self.assertEqual(image_ext_check("PNG")["ext"], "png")
        self.assertEqual(image_ext_check(".JpEg")["ext"], "jpeg")

    def test_surrounding_space_is_removed(self):
        self.assertEqual(image_ext_check("  .jpg ")["ext"], "jpg")

    # 境界と不正値: 不明な拡張子は problems で返す

    def test_unknown_ext_returns_problem_and_empty_ext(self):
        result = image_ext_check("gif")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["ext"], "")

    def test_empty_and_dot_only_are_not_ok(self):
        self.assertFalse(image_ext_check("")["ok"])
        self.assertFalse(image_ext_check(".")["ok"])

    def test_double_dot_is_not_ok(self):
        self.assertFalse(image_ext_check("..png")["ok"])

    # 型違い: str 以外は TypeError にする

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            image_ext_check(None)
        with self.assertRaises(TypeError):
            image_ext_check(1)


if __name__ == "__main__":
    unittest.main()
