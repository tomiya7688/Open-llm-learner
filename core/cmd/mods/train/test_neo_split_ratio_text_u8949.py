import unittest

from neo_split_ratio_text_u8949 import neo_split_ratio_text_u8949


class NeoSplitRatioTextU8949Test(unittest.TestCase):
    # 正常系: 百分率の整数表示を確認する

    def test_formats_integer_percent(self):
        self.assertEqual(neo_split_ratio_text_u8949(0.8, 0.2), "学習 80% / 検証 20%")
        self.assertEqual(neo_split_ratio_text_u8949(0.9, 0.1), "学習 90% / 検証 10%")

    # 範囲境界: 端の値と、許容差の内側での丸めを確認する

    def test_boundaries_and_rounding(self):
        self.assertEqual(neo_split_ratio_text_u8949(1.0, 0.0), "学習 100% / 検証 0%")
        self.assertEqual(neo_split_ratio_text_u8949(0.0, 1.0), "学習 0% / 検証 100%")
        self.assertEqual(neo_split_ratio_text_u8949(0.7, 0.3), "学習 70% / 検証 30%")
        self.assertEqual(neo_split_ratio_text_u8949(0.8, 0.2 + 1e-9), "学習 80% / 検証 20%")

    # 拒否系: 合計のずれ・負の値・型違いを確認する

    def test_rejects_wrong_sum(self):
        with self.assertRaises(ValueError):
            neo_split_ratio_text_u8949(0.8, 0.1)
        with self.assertRaises(ValueError):
            neo_split_ratio_text_u8949(0.9, 0.2)

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_split_ratio_text_u8949(-0.5, 1.5)
        with self.assertRaises(ValueError):
            neo_split_ratio_text_u8949(float("nan"), 1.0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_split_ratio_text_u8949(True, 0.0)
        with self.assertRaises(TypeError):
            neo_split_ratio_text_u8949(0.8, "0.2")


if __name__ == "__main__":
    unittest.main()
