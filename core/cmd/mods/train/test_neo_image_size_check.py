import unittest

from neo_image_size_check import image_size_check


class ImageSizeCheckTest(unittest.TestCase):
    # 正常系: 範囲内の寸法と表示の形を確認する

    def test_valid_size_text(self):
        self.assertEqual(
            image_size_check(1024, 768),
            {"ok": True, "problems": [], "text": "1024×768"},
        )

    # 境界値: 1 と 8192 は範囲内、その外は範囲外にする

    def test_min_and_max_are_ok(self):
        self.assertTrue(image_size_check(1, 1)["ok"])
        self.assertEqual(image_size_check(8192, 8192)["text"], "8192×8192")

    def test_just_above_max_is_not_ok(self):
        result = image_size_check(8193, 100)
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")

    def test_zero_is_not_ok(self):
        result = image_size_check(0, 10)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_both_out_of_range_gives_two_problems(self):
        result = image_size_check(0, 9000)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertEqual(result["text"], "")

    # 型違い: bool と float は TypeError にする

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            image_size_check(True, 10)
        with self.assertRaises(TypeError):
            image_size_check(10, False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            image_size_check(10.0, 10)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            image_size_check("10", 10)


if __name__ == "__main__":
    unittest.main()
