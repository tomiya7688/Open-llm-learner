import unittest

from neo_optimizer_name_label import optimizer_name_label


class OptimizerNameLabelTest(unittest.TestCase):
    # 正常系: 3 種類の内部名が表示名に変わることを確認する

    def test_maps_known_names(self):
        self.assertEqual(optimizer_name_label("adam"), "Adam")
        self.assertEqual(optimizer_name_label("adamw"), "AdamW")
        self.assertEqual(optimizer_name_label("sgd"), "SGD")

    # 範囲外: 対応表に無い名前は ValueError になることを確認する

    def test_unknown_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            optimizer_name_label("rmsprop")
        with self.assertRaises(ValueError):
            optimizer_name_label("Adam")
        with self.assertRaises(ValueError):
            optimizer_name_label("")

    # 型エラー: str 以外は TypeError になることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            optimizer_name_label(None)
        with self.assertRaises(TypeError):
            optimizer_name_label(["adam"])


if __name__ == "__main__":
    unittest.main()
