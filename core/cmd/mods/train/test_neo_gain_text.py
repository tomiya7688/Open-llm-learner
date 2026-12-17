import unittest

from neo_gain_text import gain_text


class GainTextTest(unittest.TestCase):
    # 正常系: 符号と小数 4 桁の表示を確認する

    def test_formats_positive_and_negative(self):
        self.assertEqual(gain_text(0.12), "+0.1200")
        self.assertEqual(gain_text(-0.05), "-0.0500")

    def test_int_is_accepted(self):
        self.assertEqual(gain_text(2), "+2.0000")
        self.assertEqual(gain_text(-1), "-1.0000")

    def test_rounds_to_four_digits(self):
        self.assertEqual(gain_text(0.123456), "+0.1235")

    # 境界値: 0.00005 の前後と 0 の扱いを確認する

    def test_zero_and_tiny_values_show_plus_minus(self):
        self.assertEqual(gain_text(0), "±0.0000")
        self.assertEqual(gain_text(0.00004), "±0.0000")
        self.assertEqual(gain_text(-0.00004), "±0.0000")

    def test_threshold_boundary_shows_sign(self):
        self.assertEqual(gain_text(0.00005), "+0.0001")
        self.assertEqual(gain_text(-0.00005), "-0.0001")

    # 型違い: bool と数値以外を確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            gain_text(True)
        with self.assertRaises(TypeError):
            gain_text(False)

    def test_rejects_non_number(self):
        with self.assertRaises(TypeError):
            gain_text("0.1")
        with self.assertRaises(TypeError):
            gain_text(None)

    # 値エラー: 有限でない値を確認する

    def test_rejects_nonfinite(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                gain_text(bad)


if __name__ == "__main__":
    unittest.main()
