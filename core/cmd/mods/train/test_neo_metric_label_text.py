import unittest

from neo_metric_label_text import metric_label_text


class TestMetricLabelTextNormal(unittest.TestCase):
    # 正常系: 指標名を表示名にする

    def test_loss(self):
        self.assertEqual(metric_label_text("loss"), "損失")

    def test_ppl(self):
        self.assertEqual(metric_label_text("ppl"), "困惑度")

    def test_acc(self):
        self.assertEqual(metric_label_text("acc"), "正答率")

    def test_loss_returns_str(self):
        self.assertIsInstance(metric_label_text("loss"), str)

    def test_ppl_returns_str(self):
        self.assertIsInstance(metric_label_text("ppl"), str)

    def test_acc_returns_str(self):
        self.assertIsInstance(metric_label_text("acc"), str)

    def test_repeated_call_same_result(self):
        self.assertEqual(metric_label_text("acc"), metric_label_text("acc"))

    def test_all_labels_distinct(self):
        labels = {metric_label_text(m) for m in ("loss", "ppl", "acc")}
        self.assertEqual(len(labels), 3)


class TestMetricLabelTextErrors(unittest.TestCase):
    # 異常系: 型違いは TypeError、未知の指標は ValueError

    def test_uppercase_value_error(self):
        with self.assertRaises(ValueError):
            metric_label_text("LOSS")

    def test_empty_value_error(self):
        with self.assertRaises(ValueError):
            metric_label_text("")

    def test_unknown_value_error(self):
        with self.assertRaises(ValueError):
            metric_label_text("accuracy")

    def test_trailing_space_value_error(self):
        with self.assertRaises(ValueError):
            metric_label_text("loss ")

    def test_none_type_error(self):
        with self.assertRaises(TypeError):
            metric_label_text(None)

    def test_int_type_error(self):
        with self.assertRaises(TypeError):
            metric_label_text(1)

    def test_bytes_type_error(self):
        with self.assertRaises(TypeError):
            metric_label_text(b"loss")

    def test_list_type_error(self):
        with self.assertRaises(TypeError):
            metric_label_text(["loss"])


if __name__ == "__main__":
    unittest.main()
