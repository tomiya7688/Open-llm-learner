import unittest

from neo_trend_arrow_text import trend_arrow_text


class TrendArrowTextTest(unittest.TestCase):
    # 正常系: 上昇・下降・横ばいの判定を確認する

    def test_positive_is_up(self):
        self.assertEqual(trend_arrow_text(0.5), "↑")

    def test_negative_is_down(self):
        self.assertEqual(trend_arrow_text(-0.2), "↓")

    def test_zero_is_flat(self):
        self.assertEqual(trend_arrow_text(0.0), "→")

    def test_negative_zero_is_flat(self):
        self.assertEqual(trend_arrow_text(-0.0), "→")

    def test_tiny_positive_is_up(self):
        self.assertEqual(trend_arrow_text(1e-12), "↑")

    def test_int_positive_is_up(self):
        self.assertEqual(trend_arrow_text(3), "↑")

    def test_int_negative_is_down(self):
        self.assertEqual(trend_arrow_text(-1), "↓")

    def test_large_positive_is_up(self):
        self.assertEqual(trend_arrow_text(1e9), "↑")

    # 拒否系: 型違いと非有限値を確認する

    def test_bool_true_is_type_error(self):
        with self.assertRaises(TypeError):
            trend_arrow_text(True)

    def test_bool_false_is_type_error(self):
        with self.assertRaises(TypeError):
            trend_arrow_text(False)

    def test_string_is_type_error(self):
        with self.assertRaises(TypeError):
            trend_arrow_text("0.5")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            trend_arrow_text(None)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            trend_arrow_text([0.5])

    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            trend_arrow_text(float("nan"))

    def test_inf_is_value_error(self):
        with self.assertRaises(ValueError):
            trend_arrow_text(float("inf"))

    def test_negative_inf_is_value_error(self):
        with self.assertRaises(ValueError):
            trend_arrow_text(float("-inf"))


if __name__ == "__main__":
    unittest.main()
