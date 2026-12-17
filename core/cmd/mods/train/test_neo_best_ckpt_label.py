import unittest

from neo_best_ckpt_label import best_ckpt_label


class BestCkptLabelTest(unittest.TestCase):
    # {"責務": {"BestCkptLabelTest": "best_ckpt_label の表示語と拒否する入力を試験する"}}

    # 正常系: 1 は「最良」、0 は「-」になることを確認する

    def test_one_is_best(self):
        self.assertEqual(best_ckpt_label(1), "最良")

    def test_zero_is_dash(self):
        self.assertEqual(best_ckpt_label(0), "-")

    def test_returns_str(self):
        self.assertIsInstance(best_ckpt_label(1), str)

    def test_best_label_is_exact_word(self):
        self.assertEqual(best_ckpt_label(1), "最良")

    def test_dash_label_is_exact_symbol(self):
        self.assertEqual(best_ckpt_label(0), "-")

    def test_labels_differ(self):
        self.assertNotEqual(best_ckpt_label(1), best_ckpt_label(0))

    def test_repeated_call_is_consistent(self):
        self.assertEqual(best_ckpt_label(1), best_ckpt_label(1))
        self.assertEqual(best_ckpt_label(0), best_ckpt_label(0))

    def test_label_is_not_empty(self):
        self.assertTrue(best_ckpt_label(0))

    # 異常系: bool と他の型は TypeError、0 と 1 以外の int は ValueError

    def test_bool_true_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label(True)

    def test_bool_false_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label(False)

    def test_str_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label("1")

    def test_float_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label(1.0)

    def test_none_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label(None)

    def test_two_is_rejected(self):
        with self.assertRaises(ValueError):
            best_ckpt_label(2)

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            best_ckpt_label(-1)

    def test_list_is_rejected(self):
        with self.assertRaises(TypeError):
            best_ckpt_label([1])


if __name__ == "__main__":
    unittest.main()
