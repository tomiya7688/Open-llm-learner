import unittest

from neo_lora_scale_text import neo_lora_scale_text


class NeoLoraScaleTextTest(unittest.TestCase):
    # 正常系: alpha÷ランクを小数 2 桁で表示することを確認する

    def test_even_division_shows_two_decimals(self):
        self.assertEqual(neo_lora_scale_text(16, 8), "スケール 2.00")

    def test_rounds_half_up_to_two_decimals(self):
        # 1÷8 = 0.125 は .5 を切り上げて 0.13 にする
        self.assertEqual(neo_lora_scale_text(1, 8), "スケール 0.13")
        # 2÷3 = 0.666… は 0.67 にする
        self.assertEqual(neo_lora_scale_text(2, 3), "スケール 0.67")

    # 異常系: 範囲外と型違いの拒否を確認する

    def test_rejects_values_below_one(self):
        with self.assertRaises(ValueError):
            neo_lora_scale_text(0, 8)
        with self.assertRaises(ValueError):
            neo_lora_scale_text(16, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_lora_scale_text(True, 8)
        with self.assertRaises(TypeError):
            neo_lora_scale_text(16, 8.0)


if __name__ == "__main__":
    unittest.main()
