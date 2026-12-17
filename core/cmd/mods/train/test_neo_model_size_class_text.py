import unittest

from neo_model_size_class_text import model_size_class_text


class ModelSizeClassTextTest(unittest.TestCase):
    # 正常系: 各区分の代表値と表示文を確認する

    def test_small_typical_value(self):
        self.assertEqual(model_size_class_text(50_000_000), {"class": "small", "text": "小（1 億未満）"})

    def test_medium_typical_value(self):
        self.assertEqual(model_size_class_text(500_000_000), {"class": "medium", "text": "中（1 億〜10 億未満）"})

    def test_large_typical_value(self):
        self.assertEqual(model_size_class_text(7_000_000_000), {"class": "large", "text": "大（10 億以上）"})

    # 境界値: 1 億と 10 億ちょうどは上の区分に入る

    def test_boundary_100_million_is_medium(self):
        self.assertEqual(model_size_class_text(100_000_000)["class"], "medium")
        self.assertEqual(model_size_class_text(99_999_999)["class"], "small")

    def test_boundary_1_billion_is_large(self):
        self.assertEqual(model_size_class_text(1_000_000_000)["class"], "large")
        self.assertEqual(model_size_class_text(999_999_999)["class"], "medium")

    def test_minimum_value_one_is_small(self):
        self.assertEqual(model_size_class_text(1)["class"], "small")

    # 値エラー系: 0 以下は ValueError

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_size_class_text(0)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            model_size_class_text(-1)

    # 型エラー系: int 以外（bool を含む）は TypeError

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            model_size_class_text(1.0e8)

    def test_bool_and_str_raise_type_error(self):
        for value in (True, "100"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    model_size_class_text(value)


if __name__ == "__main__":
    unittest.main()
