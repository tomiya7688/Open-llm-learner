import unittest

from neo_adapter_size_text import neo_adapter_size_text


class NeoAdapterSizeTextTest(unittest.TestCase):
    # 正常系: 式の計算と小数 1 桁の表示を確認する

    def test_computes_size_for_typical_values(self):
        # 2×8×4096×32×2×2 = 8388608 バイト = 8.0 MB
        self.assertEqual(neo_adapter_size_text(8, 4096, 32), "約 8.0 MB")
        # 2×16×4096×32×2×2 = 16777216 バイト = 16.0 MB
        self.assertEqual(neo_adapter_size_text(16, 4096, 32), "約 16.0 MB")

    def test_rounds_to_one_decimal_half_up(self):
        # 2×1×1×1×2×2 = 8 バイト = 0.0000076... MB は 0.0 MB
        self.assertEqual(neo_adapter_size_text(1, 1, 1), "約 0.0 MB")
        # 2×3×4096×32×2×2 = 3145728 バイト = 3.0 MB
        self.assertEqual(neo_adapter_size_text(3, 4096, 32), "約 3.0 MB")
        # 2×1×32768×1×2×2 = 262144 バイト = 0.25 MB は .5 を切り上げて 0.3 MB
        self.assertEqual(neo_adapter_size_text(1, 32768, 1), "約 0.3 MB")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_below_one(self):
        with self.assertRaises(ValueError):
            neo_adapter_size_text(0, 4096, 32)
        with self.assertRaises(ValueError):
            neo_adapter_size_text(8, 0, 32)
        with self.assertRaises(ValueError):
            neo_adapter_size_text(8, 4096, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_adapter_size_text(True, 4096, 32)
        with self.assertRaises(TypeError):
            neo_adapter_size_text(8, 4096.0, 32)
        with self.assertRaises(TypeError):
            neo_adapter_size_text(8, 4096, "32")


if __name__ == "__main__":
    unittest.main()
