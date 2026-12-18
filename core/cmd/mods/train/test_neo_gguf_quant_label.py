import unittest

from neo_gguf_quant_label import gguf_quant_label


class GgufQuantLabelTest(unittest.TestCase):
    # 正常系: 四つの量子化名がそれぞれの説明になることを確認する

    def test_q4_k_m_is_small(self):
        self.assertEqual(gguf_quant_label("Q4_K_M"), "小型・軽量")

    def test_q5_k_m_is_balance(self):
        self.assertEqual(gguf_quant_label("Q5_K_M"), "バランス")

    def test_q8_0_is_high_precision(self):
        self.assertEqual(gguf_quant_label("Q8_0"), "高精度")

    def test_f16_is_unquantized(self):
        self.assertEqual(gguf_quant_label("F16"), "非量子化")

    def test_result_is_str(self):
        self.assertIsInstance(gguf_quant_label("Q8_0"), str)

    def test_same_input_gives_same_output(self):
        self.assertEqual(gguf_quant_label("F16"), gguf_quant_label("F16"))

    def test_all_labels_are_distinct(self):
        labels = {gguf_quant_label(n) for n in ("Q4_K_M", "Q5_K_M", "Q8_0", "F16")}
        self.assertEqual(len(labels), 4)

    def test_result_is_not_empty(self):
        self.assertTrue(gguf_quant_label("Q4_K_M"))

    # 異常系: 未対応の名前と型違いを確認する

    def test_unknown_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("Q2_K")

    def test_lowercase_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("q4_k_m")

    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("")

    def test_name_with_space_raises_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("Q8_0 ")

    def test_f32_raises_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("F32")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            gguf_quant_label(8)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            gguf_quant_label(None)

    def test_bytes_raise_type_error(self):
        with self.assertRaises(TypeError):
            gguf_quant_label(b"F16")


if __name__ == "__main__":
    unittest.main()
