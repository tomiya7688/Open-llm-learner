import unittest

from neo_gguf_quant_label_u8940 import gguf_quant_label


class GgufQuantLabelTest(unittest.TestCase):
    # 正常系: 3 種類の表示名を確認する

    def test_known_kinds_give_labels(self):
        self.assertEqual(gguf_quant_label("q8_0"), "8 ビット")
        self.assertEqual(gguf_quant_label("q4_0"), "4 ビット")
        self.assertEqual(gguf_quant_label("f16"), "16 ビット")

    # 範囲境界: 似ているが対象外の種類は拒否する

    def test_unknown_kinds_raise_value_error(self):
        with self.assertRaises(ValueError):
            gguf_quant_label("Q8_0")
        with self.assertRaises(ValueError):
            gguf_quant_label("")
        with self.assertRaises(ValueError):
            gguf_quant_label("f32")

    # 型エラー: str 以外を拒否する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            gguf_quant_label(8)
        with self.assertRaises(TypeError):
            gguf_quant_label(None)


if __name__ == "__main__":
    unittest.main()
