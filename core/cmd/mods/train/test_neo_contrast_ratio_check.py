import unittest

from neo_contrast_ratio_check import neo_contrast_ratio_check


class NeoContrastRatioCheckTest(unittest.TestCase):
    # 正常系: 白と黒の比と、比が 4.5 以上かの判定を確認する

    def test_black_and_white_is_ok(self):
        result = neo_contrast_ratio_check(1.0, 0.0)
        self.assertTrue(result["ok"])
        self.assertAlmostEqual(result["ratio"], 21.0)
        self.assertEqual(result["problems"], [])

    def test_order_does_not_matter(self):
        self.assertAlmostEqual(
            neo_contrast_ratio_check(0.0, 1.0)["ratio"],
            neo_contrast_ratio_check(1.0, 0.0)["ratio"],
        )

    def test_same_luminance_is_not_ok(self):
        result = neo_contrast_ratio_check(0.5, 0.5)
        self.assertFalse(result["ok"])
        self.assertAlmostEqual(result["ratio"], 1.0)
        self.assertEqual(len(result["problems"]), 1)

    # 拒否系: 範囲外・非有限は ValueError、型違いは TypeError にする

    def test_rejects_out_of_range_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_contrast_ratio_check(1.1, 0.0)
        with self.assertRaises(ValueError):
            neo_contrast_ratio_check(0.5, -0.1)
        with self.assertRaises(ValueError):
            neo_contrast_ratio_check(float("nan"), 0.5)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_contrast_ratio_check("1.0", 0.0)
        with self.assertRaises(TypeError):
            neo_contrast_ratio_check(True, 0.0)


if __name__ == "__main__":
    unittest.main()
