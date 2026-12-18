import unittest

from neo_loss_name_label import loss_name_label


class LossNameLabelTest(unittest.TestCase):
    # 正常系: 3 種類の内部名が表示名に変わることを確認する

    def test_maps_known_names(self):
        self.assertEqual(loss_name_label("ce"), "交差エントロピー")
        self.assertEqual(loss_name_label("mse"), "平均二乗誤差")
        self.assertEqual(loss_name_label("kl"), "KL 情報量")

    # 範囲外: 対応表に無い名前は ValueError になることを確認する

    def test_unknown_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            loss_name_label("hinge")
        with self.assertRaises(ValueError):
            loss_name_label("CE")
        with self.assertRaises(ValueError):
            loss_name_label("")

    # 型エラー: str 以外は TypeError になることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            loss_name_label(None)
        with self.assertRaises(TypeError):
            loss_name_label(1)


if __name__ == "__main__":
    unittest.main()
