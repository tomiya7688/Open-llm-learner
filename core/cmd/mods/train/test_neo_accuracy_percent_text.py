import unittest

from neo_accuracy_percent_text import neo_accuracy_percent_text


class NeoAccuracyPercentTextTest(unittest.TestCase):
    # 正常系: 百分率への換算と小数1桁の表示を確認する

    def test_formats_one_decimal_place(self):
        self.assertEqual(neo_accuracy_percent_text(0.875), "正解率 87.5%")

    def test_half_rate(self):
        self.assertEqual(neo_accuracy_percent_text(0.5), "正解率 50.0%")

    def test_float_error_does_not_show_as_tail_digit(self):
        # 0.29 * 100 は 28.999... になるが、小数1桁の表示で 29.0 に収まる
        self.assertEqual(neo_accuracy_percent_text(0.29), "正解率 29.0%")

    # 境界値: 0 と 1 を float と int の両方で確認する

    def test_bounds_as_float(self):
        self.assertEqual(neo_accuracy_percent_text(0.0), "正解率 0.0%")
        self.assertEqual(neo_accuracy_percent_text(1.0), "正解率 100.0%")

    def test_bounds_as_int(self):
        self.assertEqual(neo_accuracy_percent_text(0), "正解率 0.0%")
        self.assertEqual(neo_accuracy_percent_text(1), "正解率 100.0%")

    # 拒否系: 型違い（bool を含む）と値の範囲外を確認する

    def test_rejects_bool_and_string(self):
        with self.assertRaises(TypeError):
            neo_accuracy_percent_text(True)
        with self.assertRaises(TypeError):
            neo_accuracy_percent_text("0.5")

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_accuracy_percent_text(1.01)
        with self.assertRaises(ValueError):
            neo_accuracy_percent_text(-0.01)

    def test_rejects_nan_and_infinity(self):
        with self.assertRaises(ValueError):
            neo_accuracy_percent_text(float("nan"))
        with self.assertRaises(ValueError):
            neo_accuracy_percent_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
