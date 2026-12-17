import unittest

from neo_loss_gap_text import loss_gap_text


class LossGapTextTest(unittest.TestCase):
    # 正常系: 高い側と低い側の表示を確認する

    def test_validation_higher(self):
        self.assertEqual(loss_gap_text(0.5, 0.62), "学習より 0.12 高い")

    def test_validation_lower(self):
        self.assertEqual(loss_gap_text(0.62, 0.57), "学習より 0.05 低い")

    def test_int_is_accepted(self):
        self.assertEqual(loss_gap_text(1, 2), "学習より 1.00 高い")

    # 境界値: 0 と 0.005 近辺の「ほぼ同じ」判定を確認する

    def test_equal_losses_are_almost_same(self):
        self.assertEqual(loss_gap_text(0.3, 0.3), "ほぼ同じ")

    def test_tiny_gap_is_almost_same(self):
        self.assertEqual(loss_gap_text(0.5, 0.504), "ほぼ同じ")
        self.assertEqual(loss_gap_text(0.5, 0.496), "ほぼ同じ")

    def test_gap_just_over_threshold_is_shown(self):
        self.assertEqual(loss_gap_text(0.5, 0.51), "学習より 0.01 高い")

    # 値エラー: 負の値と有限でない値を確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            loss_gap_text(-0.1, 0.5)
        with self.assertRaises(ValueError):
            loss_gap_text(0.5, -0.1)

    def test_nonfinite_raises_value_error(self):
        with self.assertRaises(ValueError):
            loss_gap_text(float("nan"), 0.5)
        with self.assertRaises(ValueError):
            loss_gap_text(0.5, float("inf"))

    # 型違い: bool と数値以外を確認する

    def test_bool_and_string_raise_type_error(self):
        with self.assertRaises(TypeError):
            loss_gap_text(True, 0.5)
        with self.assertRaises(TypeError):
            loss_gap_text(0.5, "0.6")


if __name__ == "__main__":
    unittest.main()
