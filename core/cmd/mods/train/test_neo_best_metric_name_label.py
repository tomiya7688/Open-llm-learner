import unittest

from neo_best_metric_name_label import neo_best_metric_name_label


class BestMetricNameLabelTest(unittest.TestCase):
    # 正常系: 3 種類の基準名がそれぞれのラベルになる

    def test_loss_label(self):
        self.assertEqual(neo_best_metric_name_label("loss"), "損失")

    def test_ppl_label(self):
        self.assertEqual(neo_best_metric_name_label("ppl"), "困惑度")

    def test_acc_label(self):
        self.assertEqual(neo_best_metric_name_label("acc"), "正解率")

    # 範囲境界: 大文字・前後の空白は別の名前として扱い、ValueError にする

    def test_uppercase_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_best_metric_name_label("LOSS")

    def test_surrounding_space_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_best_metric_name_label(" loss ")

    def test_empty_string_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_best_metric_name_label("")

    def test_unknown_name_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_best_metric_name_label("f1")

    # 型エラー: str 以外は TypeError になる

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_name_label(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_name_label(b"loss")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_name_label(True)


if __name__ == "__main__":
    unittest.main()
