import unittest

from neo_eval_best_label import neo_eval_best_label


class NeoEvalBestLabelTest(unittest.TestCase):
    # 正常系: True と False をそれぞれラベルにする

    def test_true_is_best(self):
        self.assertEqual(neo_eval_best_label(True), "最良")

    def test_false_is_other(self):
        self.assertEqual(neo_eval_best_label(False), "他")

    # 異常系: bool 以外は型違いとして TypeError にする

    def test_int_one_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_best_label(1)

    def test_int_zero_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_best_label(0)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_best_label("最良")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_best_label(None)


if __name__ == "__main__":
    unittest.main()
