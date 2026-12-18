import unittest

from neo_val_loss_gap_label import neo_val_loss_gap_label


class NeoValLossGapLabelTest(unittest.TestCase):
    # 正常系: 差が学習損失の 0.2 倍以下かどうかで判定する

    def test_small_gap_is_no_overfit(self):
        self.assertEqual(neo_val_loss_gap_label(1.0, 1.2), "過学習なし")
        self.assertEqual(neo_val_loss_gap_label(1.0, 0.8), "過学習なし")

    def test_large_gap_is_overfit_suspect(self):
        self.assertEqual(neo_val_loss_gap_label(1.0, 1.21), "過学習の疑い")
        self.assertEqual(neo_val_loss_gap_label(1.0, 0.5), "過学習の疑い")

    def test_zero_train_loss_boundary(self):
        self.assertEqual(neo_val_loss_gap_label(0.0, 0.0), "過学習なし")
        self.assertEqual(neo_val_loss_gap_label(0.0, 0.1), "過学習の疑い")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_val_loss_gap_label(-0.1, 1.0)
        with self.assertRaises(ValueError):
            neo_val_loss_gap_label(1.0, -0.1)
        with self.assertRaises(ValueError):
            neo_val_loss_gap_label(float("nan"), 1.0)
        with self.assertRaises(ValueError):
            neo_val_loss_gap_label(1.0, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_val_loss_gap_label(True, 1.0)
        with self.assertRaises(TypeError):
            neo_val_loss_gap_label(1.0, "1.0")


if __name__ == "__main__":
    unittest.main()
