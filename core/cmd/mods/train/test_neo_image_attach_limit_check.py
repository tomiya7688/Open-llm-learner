import unittest

from neo_image_attach_limit_check import image_attach_limit_check


class ImageAttachLimitCheckTest(unittest.TestCase):
    # 正常系: 境界を含む範囲内の枚数を確認する

    def test_zero_is_ok(self):
        self.assertEqual(image_attach_limit_check(0), {"ok": True, "problems": []})

    def test_ten_is_ok(self):
        self.assertEqual(image_attach_limit_check(10), {"ok": True, "problems": []})

    def test_middle_value_is_ok(self):
        self.assertTrue(image_attach_limit_check(5)["ok"])

    def test_one_is_ok(self):
        self.assertTrue(image_attach_limit_check(1)["ok"])

    # 拒否系: 範囲外と型違いを確認する

    def test_eleven_is_rejected(self):
        result = image_attach_limit_check(11)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像の枚数が範囲外"])

    def test_negative_is_rejected(self):
        result = image_attach_limit_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像の枚数が範囲外"])

    def test_large_is_rejected(self):
        self.assertFalse(image_attach_limit_check(100)["ok"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            image_attach_limit_check(True)
        with self.assertRaises(TypeError):
            image_attach_limit_check(False)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            image_attach_limit_check(2.0)
        with self.assertRaises(TypeError):
            image_attach_limit_check("2")


    def test_two_is_ok(self):
        self.assertTrue(image_attach_limit_check(2)["ok"])

    def test_three_is_ok(self):
        self.assertTrue(image_attach_limit_check(3)["ok"])

    def test_seven_is_ok(self):
        self.assertTrue(image_attach_limit_check(7)["ok"])

    def test_nine_is_ok(self):
        self.assertTrue(image_attach_limit_check(9)["ok"])

    def test_problem_text_for_eleven(self):
        self.assertEqual(image_attach_limit_check(11)["problems"], ["画像の枚数が範囲外"])

    def test_minus_one_problem_text(self):
        self.assertEqual(image_attach_limit_check(-1)["problems"], ["画像の枚数が範囲外"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            image_attach_limit_check(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            image_attach_limit_check([1])

    def test_rejects_nan_float(self):
        with self.assertRaises(TypeError):
            image_attach_limit_check(float("nan"))


if __name__ == "__main__":
    unittest.main()
