import unittest

from neo_recall_text import recall_text


class RecallTextTest(unittest.TestCase):
    # 正常系: 小数第3位の整形と境界値を確認する

    def test_formats_typical_value(self):
        self.assertEqual(recall_text(0.8), "再現率 0.800")

    def test_formats_zero(self):
        self.assertEqual(recall_text(0.0), "再現率 0.000")

    def test_formats_one(self):
        self.assertEqual(recall_text(1.0), "再現率 1.000")

    def test_rounds_to_third_decimal(self):
        self.assertEqual(recall_text(0.12345), "再現率 0.123")

    def test_accepts_int_zero_and_one(self):
        self.assertEqual(recall_text(0), "再現率 0.000")
        self.assertEqual(recall_text(1), "再現率 1.000")

    def test_formats_small_value(self):
        self.assertEqual(recall_text(0.0004), "再現率 0.000")

    def test_formats_value_near_one(self):
        self.assertEqual(recall_text(0.9999), "再現率 1.000")

    def test_formats_half(self):
        self.assertEqual(recall_text(0.5), "再現率 0.500")

    # 拒否系: 範囲外・NaN・型違いを確認する

    def test_rejects_below_zero(self):
        with self.assertRaises(ValueError):
            recall_text(-0.1)

    def test_rejects_above_one(self):
        with self.assertRaises(ValueError):
            recall_text(1.1)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            recall_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            recall_text(float("inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            recall_text(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            recall_text("0.5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            recall_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            recall_text([0.5])


if __name__ == "__main__":
    unittest.main()
