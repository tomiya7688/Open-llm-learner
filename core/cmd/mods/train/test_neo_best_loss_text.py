import unittest

from neo_best_loss_text import neo_best_loss_text


class NeoBestLossTextTest(unittest.TestCase):
    # 正常系: 最小値・位置・小数 4 桁の表示を確認する

    def test_shows_min_value_and_one_based_step(self):
        self.assertEqual(neo_best_loss_text([0.5, 0.1234, 0.9]), "最良 0.1234（ステップ 2）")

    def test_first_position_wins_on_tie(self):
        self.assertEqual(neo_best_loss_text([0.2, 0.1, 0.1]), "最良 0.1000（ステップ 2）")

    def test_formats_four_decimals(self):
        self.assertEqual(neo_best_loss_text([3]), "最良 3.0000（ステップ 1）")

    # 拒否系: 空・非数・有限でない値と型違いを確認する

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            neo_best_loss_text([])

    def test_rejects_nonfinite_value(self):
        with self.assertRaises(ValueError):
            neo_best_loss_text([0.1, float("nan")])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_best_loss_text([True, 0.1])
        with self.assertRaises(TypeError):
            neo_best_loss_text("0.1")
        with self.assertRaises(TypeError):
            neo_best_loss_text([0.1, "x"])


if __name__ == "__main__":
    unittest.main()
