import unittest

from neo_image_format_check import image_format_check


class ImageFormatCheckTest(unittest.TestCase):
    # 正常系: 許可の集まりに入っている形式は ok
    def test_normal_ok(self):
        self.assertEqual(image_format_check("png", ["png", "jpg"]), {"ok": True, "problems": []})

    # 正常系: 集まりの型は tuple・set でも判定できる
    def test_collection_types(self):
        self.assertTrue(image_format_check("webp", ("webp",))["ok"])
        self.assertTrue(image_format_check("jpg", {"jpg"})["ok"])

    # 正常系: 許可に入っていない形式は problems に記録する
    def test_not_allowed(self):
        result = image_format_check("webp", ["png", "jpg"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像の形式が未対応"])

    # 範囲境界: 許可の集まりが空なら、どの形式も未対応になる
    def test_empty_allowed(self):
        self.assertFalse(image_format_check("png", [])["ok"])

    # 型エラー: fmt が str でない、allowed が集まりでない、要素が str でない場合は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            image_format_check(1, ["png"])
        with self.assertRaises(TypeError):
            image_format_check("png", "png")
        with self.assertRaises(TypeError):
            image_format_check("png", ["png", 1])

    # 範囲エラー: png・jpg・webp 以外の形式は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            image_format_check("gif", ["png", "gif"])


if __name__ == "__main__":
    unittest.main()
