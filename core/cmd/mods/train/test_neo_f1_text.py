import unittest

from neo_f1_text import f1_text


class F1TextTest(unittest.TestCase):
    # 正常系: 小数第3位の整形と境界値を確認する

    def test_formats_typical_value(self):
        self.assertEqual(f1_text(0.833), "F1 0.833")

    def test_rounds_repeating_value(self):
        self.assertEqual(f1_text(5 / 6), "F1 0.833")

    def test_formats_zero(self):
        self.assertEqual(f1_text(0.0), "F1 0.000")

    def test_formats_one(self):
        self.assertEqual(f1_text(1.0), "F1 1.000")

    def test_accepts_int_zero_and_one(self):
        self.assertEqual(f1_text(0), "F1 0.000")
        self.assertEqual(f1_text(1), "F1 1.000")

    def test_formats_small_value(self):
        self.assertEqual(f1_text(0.0001), "F1 0.000")

    def test_formats_value_near_one(self):
        self.assertEqual(f1_text(0.99999), "F1 1.000")

    def test_formats_half(self):
        self.assertEqual(f1_text(0.5), "F1 0.500")

    # 拒否系: 範囲外・NaN・型違いを確認する

    def test_rejects_below_zero(self):
        with self.assertRaises(ValueError):
            f1_text(-0.01)

    def test_rejects_above_one(self):
        with self.assertRaises(ValueError):
            f1_text(1.01)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            f1_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            f1_text(float("-inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            f1_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            f1_text("0.8")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            f1_text(None)

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            f1_text({"f1": 0.8})


if __name__ == "__main__":
    unittest.main()
