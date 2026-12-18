import unittest

from neo_missing_rate_label import neo_missing_rate_label


class NeoMissingRateLabelTest(unittest.TestCase):
    # 正常系: 段階ごとのラベルを確認する

    def test_labels_by_range(self):
        self.assertEqual(neo_missing_rate_label(0.0), "ほぼ欠けなし")
        self.assertEqual(neo_missing_rate_label(0.2), "一部欠けあり")
        self.assertEqual(neo_missing_rate_label(0.9), "欠けが多い")

    def test_boundaries_are_inclusive_on_lower_label(self):
        self.assertEqual(neo_missing_rate_label(0.05), "ほぼ欠けなし")
        self.assertEqual(neo_missing_rate_label(0.3), "一部欠けあり")
        self.assertEqual(neo_missing_rate_label(0.31), "欠けが多い")

    def test_accepts_int_bounds(self):
        self.assertEqual(neo_missing_rate_label(0), "ほぼ欠けなし")
        self.assertEqual(neo_missing_rate_label(1), "欠けが多い")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_missing_rate_label(-0.01)
        with self.assertRaises(ValueError):
            neo_missing_rate_label(1.01)
        with self.assertRaises(ValueError):
            neo_missing_rate_label(float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_missing_rate_label(True)
        with self.assertRaises(TypeError):
            neo_missing_rate_label("0.1")


if __name__ == "__main__":
    unittest.main()
