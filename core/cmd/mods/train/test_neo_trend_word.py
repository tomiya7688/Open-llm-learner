import unittest

from neo_trend_word import neo_trend_word


class NeoTrendWordTest(unittest.TestCase):
    # 正常系: 改善・悪化・横ばいの3つの語を確認する

    def test_improvement_when_loss_decreases(self):
        self.assertEqual(neo_trend_word(0.5, 0.4), "改善")

    def test_worsening_when_loss_increases(self):
        self.assertEqual(neo_trend_word(0.4, 0.5), "悪化")

    def test_flat_when_loss_is_same(self):
        self.assertEqual(neo_trend_word(0.5, 0.5), "横ばい")

    def test_flat_when_difference_is_small(self):
        self.assertEqual(neo_trend_word(0.5, 0.5005), "横ばい")

    # 境界値: 差がちょうど 0.001 の時は横ばいにせず、向きで判定する

    def test_exact_threshold_counts_as_worsening(self):
        self.assertEqual(neo_trend_word(0.0, 0.001), "悪化")

    def test_exact_threshold_counts_as_improvement(self):
        self.assertEqual(neo_trend_word(0.001, 0.0), "改善")

    def test_int_arguments_are_accepted(self):
        self.assertEqual(neo_trend_word(1, 0), "改善")

    # 拒否系: 型違い（bool を含む）、負、NaN、無限大を確認する

    def test_rejects_bool_and_string(self):
        with self.assertRaises(TypeError):
            neo_trend_word(True, 0.5)
        with self.assertRaises(TypeError):
            neo_trend_word(0.5, "0.4")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_trend_word(-0.1, 0.5)
        with self.assertRaises(ValueError):
            neo_trend_word(0.5, -0.1)

    def test_rejects_nan_and_infinity(self):
        with self.assertRaises(ValueError):
            neo_trend_word(0.5, float("nan"))
        with self.assertRaises(ValueError):
            neo_trend_word(float("inf"), 0.5)


if __name__ == "__main__":
    unittest.main()
