import unittest

from neo_precision_label_text import neo_precision_label_text


class NeoPrecisionLabelTextTest(unittest.TestCase):
    # 正常系: 4 種類の精度の表示名を確認する

    def test_maps_each_precision_to_label(self):
        self.assertEqual(neo_precision_label_text("fp32"), "32 ビット")
        self.assertEqual(neo_precision_label_text("fp16"), "16 ビット")
        self.assertEqual(neo_precision_label_text("bf16"), "16 ビット（bf16）")
        self.assertEqual(neo_precision_label_text("int8"), "8 ビット")

    # 拒否系: 対応表に無い名前と型違いを確認する

    def test_rejects_unknown_precision(self):
        with self.assertRaises(ValueError):
            neo_precision_label_text("fp64")
        with self.assertRaises(ValueError):
            neo_precision_label_text("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_precision_label_text(16)


if __name__ == "__main__":
    unittest.main()
