import unittest

from neo_image_size_check_u8999 import image_size_check_u8999


class ImageSizeCheckU8999Test(unittest.TestCase):
    # 正常系: 画素数が上限以下なら ok
    def test_normal_ok(self):
        self.assertEqual(image_size_check_u8999(100, 100, 20000), {"ok": True, "problems": []})

    # 範囲境界: 画素数が上限と同じなら ok、1 画素でも超えると問題
    def test_boundary(self):
        self.assertTrue(image_size_check_u8999(100, 200, 20000)["ok"])
        result = image_size_check_u8999(100, 201, 20000)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像が大きすぎる"])

    # 範囲境界: 縦横と上限が 1 の場合は有効
    def test_minimum_values(self):
        self.assertTrue(image_size_check_u8999(1, 1, 1)["ok"])

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            image_size_check_u8999("100", 100, 20000)
        with self.assertRaises(TypeError):
            image_size_check_u8999(100, True, 20000)
        with self.assertRaises(TypeError):
            image_size_check_u8999(100, 100, 2.0)

    # 範囲エラー: 0 以下の縦横、上限 0 は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            image_size_check_u8999(0, 100, 20000)
        with self.assertRaises(ValueError):
            image_size_check_u8999(100, -1, 20000)
        with self.assertRaises(ValueError):
            image_size_check_u8999(100, 100, 0)


if __name__ == "__main__":
    unittest.main()
