import unittest

from neo_score_delta_text import neo_score_delta_text


class NeoScoreDeltaTextTest(unittest.TestCase):
    # 正常系: 符号付き小数 3 桁の表示を確認する

    def test_positive_and_negative_delta(self):
        self.assertEqual(neo_score_delta_text(0.5, 0.512), "+0.012")
        self.assertEqual(neo_score_delta_text(0.5, 0.496), "-0.004")

    def test_zero_delta_is_signed(self):
        self.assertEqual(neo_score_delta_text(1, 1), "+0.000")

    # 拒否系: 型違いと有限でない値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_score_delta_text(True, 0.5)
        with self.assertRaises(TypeError):
            neo_score_delta_text(0.5, "0.6")

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_score_delta_text(float("nan"), 0.5)
        with self.assertRaises(ValueError):
            neo_score_delta_text(0.5, float("inf"))
