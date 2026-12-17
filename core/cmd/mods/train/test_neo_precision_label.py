import unittest

from neo_precision_label import neo_precision_label


class NeoPrecisionLabelTest(unittest.TestCase):
    # 正常系: 既知の精度名が表示名になることを確認する

    def test_fp32_label(self):
        self.assertEqual(neo_precision_label("fp32"), "32 ビット浮動小数")

    def test_fp16_label(self):
        self.assertEqual(neo_precision_label("fp16"), "16 ビット浮動小数")

    def test_bf16_label(self):
        self.assertEqual(neo_precision_label("bf16"), "bf16")

    def test_returns_str(self):
        self.assertIsInstance(neo_precision_label("fp16"), str)

    def test_fp32_and_fp16_labels_differ(self):
        self.assertNotEqual(neo_precision_label("fp32"), neo_precision_label("fp16"))

    def test_label_is_not_empty_for_fp32(self):
        self.assertTrue(neo_precision_label("fp32"))

    def test_bf16_label_is_lowercase(self):
        self.assertEqual(neo_precision_label("bf16"), neo_precision_label("bf16").lower())

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_precision_label("fp16"), neo_precision_label("fp16"))

    # 異常系: 未知の名前と型違いを確認する

    def test_unknown_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_label("fp8")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_label("FP32")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_label("")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_label(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_label(32)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_label(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_precision_label(["fp32"])

    def test_whitespace_padded_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_precision_label(" fp16")


if __name__ == "__main__":
    unittest.main()
