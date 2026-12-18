import unittest

from neo_best_step_label import neo_best_step_label


class NeoBestStepLabelTest(unittest.TestCase):
    # 正常系: 0 を含むステップ番号の表示を確認する

    def test_formats_step_number(self):
        self.assertEqual(neo_best_step_label(0), "最良: ステップ 0")
        self.assertEqual(neo_best_step_label(120), "最良: ステップ 120")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_step(self):
        with self.assertRaises(ValueError):
            neo_best_step_label(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_best_step_label(True)
        with self.assertRaises(TypeError):
            neo_best_step_label(3.0)
