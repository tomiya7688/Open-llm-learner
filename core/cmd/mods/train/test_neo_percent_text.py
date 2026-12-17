import unittest

from neo_percent_text import percent_text


class PercentTextTest(unittest.TestCase):
    # 正常系: 整数割合と小数割合の表示を確認する

    def test_formats_typical_ratio(self):
        self.assertEqual(percent_text(0.42), "42%")

    def test_formats_integer_ratio_zero_and_one(self):
        self.assertEqual(percent_text(0), "0%")
        self.assertEqual(percent_text(1), "100%")

    # 境界値: 0.0 と 1.0 の両端と .5 の切り上げを確認する

    def test_boundaries_are_inclusive(self):
        self.assertEqual(percent_text(0.0), "0%")
        self.assertEqual(percent_text(1.0), "100%")

    def test_rounds_half_up(self):
        self.assertEqual(percent_text(0.125), "13%")
        self.assertEqual(percent_text(0.124), "12%")

    # 拒否系: 範囲外と非有限値を確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            percent_text(-0.01)
        with self.assertRaises(ValueError):
            percent_text(1.01)

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            percent_text(float("nan"))
        with self.assertRaises(ValueError):
            percent_text(float("inf"))

    # 型エラー: bool や文字列を数値として受け付けないことを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            percent_text(True)
        with self.assertRaises(TypeError):
            percent_text("0.5")
        with self.assertRaises(TypeError):
            percent_text(None)


if __name__ == "__main__":
    unittest.main()
