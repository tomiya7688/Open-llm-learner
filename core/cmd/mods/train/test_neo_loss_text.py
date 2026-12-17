import unittest

from neo_loss_text import neo_loss_text


class NeoLossTextTest(unittest.TestCase):
    # 正常系: 小数4桁の表示と、整数・小さな値の扱いを確認する

    def test_formats_four_decimal_places(self):
        self.assertEqual(neo_loss_text(0.1234), "損失 0.1234")

    def test_pads_short_values_to_four_decimals(self):
        self.assertEqual(neo_loss_text(2.5), "損失 2.5000")

    def test_accepts_int(self):
        self.assertEqual(neo_loss_text(3), "損失 3.0000")

    # 境界値: 0 と -0.0 の扱い、丸めの桁を確認する

    def test_zero_and_negative_zero_look_the_same(self):
        self.assertEqual(neo_loss_text(0.0), "損失 0.0000")
        self.assertEqual(neo_loss_text(-0.0), "損失 0.0000")

    def test_rounds_to_four_decimals(self):
        self.assertEqual(neo_loss_text(1.00004), "損失 1.0000")
        self.assertEqual(neo_loss_text(1.99996), "損失 2.0000")

    # 拒否系: 型違い（bool を含む）と値の範囲外を確認する

    def test_rejects_bool_and_non_number(self):
        with self.assertRaises(TypeError):
            neo_loss_text(True)
        with self.assertRaises(TypeError):
            neo_loss_text("0.1")
        with self.assertRaises(TypeError):
            neo_loss_text(None)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_loss_text(-0.001)

    def test_rejects_nan_and_infinity(self):
        with self.assertRaises(ValueError):
            neo_loss_text(float("nan"))
        with self.assertRaises(ValueError):
            neo_loss_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
