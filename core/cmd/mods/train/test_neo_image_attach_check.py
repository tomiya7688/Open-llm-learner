import unittest

from neo_image_attach_check import image_attach_check


class ImageAttachCheckTest(unittest.TestCase):
    # 正常系: 枚数が上限以下なら ok
    def test_normal_ok(self):
        self.assertEqual(image_attach_check(1, 4), {"ok": True, "problems": []})

    # 範囲境界: 枚数が上限と同じなら ok、1 枚超えると問題
    def test_boundary(self):
        self.assertTrue(image_attach_check(4, 4)["ok"])
        result = image_attach_check(5, 4)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["添付枚数が上限超過"])

    # 範囲境界: 枚数 0 と上限 1 は有効
    def test_minimum_values(self):
        self.assertTrue(image_attach_check(0, 1)["ok"])

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            image_attach_check("1", 4)
        with self.assertRaises(TypeError):
            image_attach_check(1, False)
        with self.assertRaises(TypeError):
            image_attach_check(1.5, 4)

    # 範囲エラー: 枚数が負、上限が 0 は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            image_attach_check(-1, 4)
        with self.assertRaises(ValueError):
            image_attach_check(1, 0)


if __name__ == "__main__":
    unittest.main()
