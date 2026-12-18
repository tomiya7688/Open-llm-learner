import unittest

from neo_image_count_text import image_count_text


class TestImageCountText(unittest.TestCase):
    # 正常系: 枚数を「画像 N 枚」にする
    def test_zero(self):
        self.assertEqual(image_count_text(0), "画像 0 枚")

    def test_one(self):
        self.assertEqual(image_count_text(1), "画像 1 枚")

    def test_three(self):
        self.assertEqual(image_count_text(3), "画像 3 枚")

    def test_large(self):
        self.assertEqual(image_count_text(120), "画像 120 枚")

    def test_result_is_str(self):
        self.assertIsInstance(image_count_text(2), str)

    def test_starts_with_label(self):
        self.assertTrue(image_count_text(5).startswith("画像 "))

    def test_ends_with_unit(self):
        self.assertTrue(image_count_text(5).endswith(" 枚"))

    def test_repeat_call_same_result(self):
        self.assertEqual(image_count_text(4), image_count_text(4))

    # 異常系: 型違い・負の枚数
    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text(1.0)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text(True)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text("2")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text(None)

    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            image_count_text(-1)

    def test_large_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            image_count_text(-100)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text([1])

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            image_count_text(b"1")


if __name__ == "__main__":
    unittest.main()
