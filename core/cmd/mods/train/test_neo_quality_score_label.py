import unittest

from neo_quality_score_label import neo_quality_score_label


class NeoQualityScoreLabelTest(unittest.TestCase):
    # 正常系: 点の範囲ごとのラベルを確認する

    def test_labels_by_range(self):
        self.assertEqual(neo_quality_score_label(90), "良い")
        self.assertEqual(neo_quality_score_label(60), "普通")
        self.assertEqual(neo_quality_score_label(10), "要確認")

    def test_boundaries_are_inclusive_on_upper_label(self):
        self.assertEqual(neo_quality_score_label(80), "良い")
        self.assertEqual(neo_quality_score_label(79), "普通")
        self.assertEqual(neo_quality_score_label(50), "普通")
        self.assertEqual(neo_quality_score_label(49), "要確認")

    def test_accepts_range_ends(self):
        self.assertEqual(neo_quality_score_label(0), "要確認")
        self.assertEqual(neo_quality_score_label(100), "良い")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_quality_score_label(-1)
        with self.assertRaises(ValueError):
            neo_quality_score_label(101)

    def test_rejects_bool_float_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_quality_score_label(True)
        with self.assertRaises(TypeError):
            neo_quality_score_label(80.0)
        with self.assertRaises(TypeError):
            neo_quality_score_label("80")


if __name__ == "__main__":
    unittest.main()
