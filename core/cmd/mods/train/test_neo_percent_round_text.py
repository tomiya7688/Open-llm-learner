import unittest

from neo_percent_round_text import neo_percent_round_text


class NeoPercentRoundTextTest(unittest.TestCase):
    # 正常系: 百分率の整数化と四捨五入を確認する

    def test_zero_and_one(self):
        self.assertEqual(neo_percent_round_text(0), "0%")
        self.assertEqual(neo_percent_round_text(1), "100%")
        self.assertEqual(neo_percent_round_text(0.0), "0%")
        self.assertEqual(neo_percent_round_text(1.0), "100%")

    def test_typical_value(self):
        self.assertEqual(neo_percent_round_text(0.73), "73%")

    def test_rounds_down_below_half(self):
        self.assertEqual(neo_percent_round_text(0.504), "50%")

    def test_rounds_up_at_half(self):
        self.assertEqual(neo_percent_round_text(0.735), "74%")

    def test_rounds_up_above_half(self):
        self.assertEqual(neo_percent_round_text(0.996), "100%")

    def test_small_value(self):
        self.assertEqual(neo_percent_round_text(0.004), "0%")
        self.assertEqual(neo_percent_round_text(0.005), "1%")

    def test_int_zero_or_one_is_allowed(self):
        self.assertEqual(neo_percent_round_text(1), "100%")

    def test_fraction_near_one(self):
        self.assertEqual(neo_percent_round_text(0.999), "100%")

    # 拒否系: 範囲外・非有限・型違いを確認する

    def test_rejects_below_zero(self):
        with self.assertRaises(ValueError):
            neo_percent_round_text(-0.01)

    def test_rejects_above_one(self):
        with self.assertRaises(ValueError):
            neo_percent_round_text(1.01)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_percent_round_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            neo_percent_round_text(float("inf"))
        with self.assertRaises(ValueError):
            neo_percent_round_text(float("-inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_percent_round_text(True)
        with self.assertRaises(TypeError):
            neo_percent_round_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_percent_round_text("0.5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_percent_round_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_percent_round_text([0.5])


if __name__ == "__main__":
    unittest.main()
