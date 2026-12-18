import unittest

from neo_metric_row_text import neo_metric_row_text


class NeoMetricRowTextTest(unittest.TestCase):
    # 正常系: 表の 1 行と小数 4 桁の書式を確認する

    def test_basic_row(self):
        self.assertEqual(neo_metric_row_text("loss", 0.5), "| loss | 0.5000 |")

    def test_value_is_fixed_to_four_decimals(self):
        self.assertEqual(neo_metric_row_text("acc", 0.123456), "| acc | 0.1235 |")

    def test_integer_value_is_shown_with_four_decimals(self):
        self.assertEqual(neo_metric_row_text("steps", 3), "| steps | 3.0000 |")

    def test_zero_value(self):
        self.assertEqual(neo_metric_row_text("grad", 0.0), "| grad | 0.0000 |")

    def test_negative_value_is_allowed(self):
        self.assertEqual(neo_metric_row_text("delta", -1.5), "| delta | -1.5000 |")

    def test_japanese_name_is_allowed(self):
        self.assertEqual(neo_metric_row_text("正解率", 0.9), "| 正解率 | 0.9000 |")

    def test_name_with_spaces_inside_is_kept(self):
        self.assertEqual(neo_metric_row_text("val loss", 2.0), "| val loss | 2.0000 |")

    def test_large_value(self):
        self.assertEqual(neo_metric_row_text("size", 1234.5), "| size | 1234.5000 |")

    # 異常系: 型違い・空の名前・表を壊す文字・有限でない値を確認する

    def test_rejects_non_string_name(self):
        with self.assertRaises(TypeError):
            neo_metric_row_text(1, 0.5)

    def test_rejects_none_name(self):
        with self.assertRaises(TypeError):
            neo_metric_row_text(None, 0.5)

    def test_rejects_bool_value(self):
        with self.assertRaises(TypeError):
            neo_metric_row_text("loss", True)

    def test_rejects_string_value(self):
        with self.assertRaises(TypeError):
            neo_metric_row_text("loss", "0.5")

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("", 0.5)

    def test_rejects_blank_name(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("   ", 0.5)

    def test_rejects_pipe_in_name(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("a|b", 0.5)

    def test_rejects_newline_in_name(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("loss\nx", 0.5)

    def test_rejects_nan_value(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("loss", float("nan"))

    def test_rejects_infinite_value(self):
        with self.assertRaises(ValueError):
            neo_metric_row_text("loss", float("inf"))


if __name__ == "__main__":
    unittest.main()
