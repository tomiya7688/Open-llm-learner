import unittest

from neo_loss_trend_label import neo_loss_trend_label


class NeoLossTrendLabelTest(unittest.TestCase):
    # 正常系: 下がる・上がる・横ばいの各ラベルを確認する

    def test_decreasing_is_improving(self):
        self.assertEqual(neo_loss_trend_label([1.0, 0.8, 0.5]), "改善中")

    def test_increasing_is_worsening(self):
        self.assertEqual(neo_loss_trend_label([0.5, 0.7, 0.9]), "悪化中")

    def test_tiny_difference_is_flat(self):
        self.assertEqual(neo_loss_trend_label([0.5, 0.5000005]), "横ばい")
        self.assertEqual(neo_loss_trend_label([0.5, 0.5]), "横ばい")

    # 拒否系: 件数と型違いを確認する

    def test_rejects_too_few_items(self):
        with self.assertRaises(ValueError):
            neo_loss_trend_label([0.5])
        with self.assertRaises(ValueError):
            neo_loss_trend_label([])

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_loss_trend_label([0.5, float("inf")])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_loss_trend_label((0.5, 0.4))
        with self.assertRaises(TypeError):
            neo_loss_trend_label([0.5, True])
        with self.assertRaises(TypeError):
            neo_loss_trend_label([0.5, "0.4"])


if __name__ == "__main__":
    unittest.main()
