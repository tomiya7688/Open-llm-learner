import unittest

from neo_confusion_cell_text import neo_confusion_cell_text


class ConfusionCellTextTest(unittest.TestCase):
    # 正常系: 4 種類の表示と件数の境界を確認する

    def test_tp_text(self):
        self.assertEqual(neo_confusion_cell_text("TP", 12), "TP 12")

    def test_fp_text(self):
        self.assertEqual(neo_confusion_cell_text("FP", 3), "FP 3")

    def test_fn_text(self):
        self.assertEqual(neo_confusion_cell_text("FN", 5), "FN 5")

    def test_tn_text(self):
        self.assertEqual(neo_confusion_cell_text("TN", 100), "TN 100")

    def test_zero_count_is_allowed(self):
        self.assertEqual(neo_confusion_cell_text("FP", 0), "FP 0")

    def test_large_count_is_not_grouped(self):
        self.assertEqual(neo_confusion_cell_text("TN", 1234567), "TN 1234567")

    def test_returns_str(self):
        self.assertIsInstance(neo_confusion_cell_text("TP", 1), str)

    def test_kind_is_kept_as_given(self):
        self.assertTrue(neo_confusion_cell_text("FN", 7).startswith("FN "))

    # 異常系: 未知の種類・負の件数・型違いを確認する

    def test_unknown_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_confusion_cell_text("XX", 1)

    def test_lowercase_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_confusion_cell_text("tp", 1)

    def test_empty_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_confusion_cell_text("", 1)

    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_confusion_cell_text("TP", -1)

    def test_none_kind_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_confusion_cell_text(None, 1)

    def test_int_kind_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_confusion_cell_text(1, 1)

    def test_float_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_confusion_cell_text("TP", 12.0)

    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_confusion_cell_text("TP", True)

    def test_str_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_confusion_cell_text("TP", "12")


if __name__ == "__main__":
    unittest.main()
