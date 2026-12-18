import unittest

from neo_grad_norm_label import neo_grad_norm_label


class GradNormLabelTest(unittest.TestCase):
    # 正常系: 段階ごとに正しいラベルを返す

    def test_small_value_is_stable(self):
        self.assertEqual(neo_grad_norm_label(1.5), "安定")

    def test_middle_value_is_large(self):
        self.assertEqual(neo_grad_norm_label(50.0), "大きい")

    def test_big_value_is_divergence_risk(self):
        self.assertEqual(neo_grad_norm_label(500.0), "発散の恐れ")

    def test_int_value_is_accepted(self):
        self.assertEqual(neo_grad_norm_label(3), "安定")

    # 範囲境界: 10 と 100 は上の段階に入る

    def test_zero_is_stable(self):
        self.assertEqual(neo_grad_norm_label(0.0), "安定")

    def test_just_below_ten_is_stable(self):
        self.assertEqual(neo_grad_norm_label(9.999), "安定")

    def test_ten_is_large(self):
        self.assertEqual(neo_grad_norm_label(10.0), "大きい")

    def test_just_below_hundred_is_large(self):
        self.assertEqual(neo_grad_norm_label(99.999), "大きい")

    def test_hundred_is_divergence_risk(self):
        self.assertEqual(neo_grad_norm_label(100.0), "発散の恐れ")

    # 異常系: 負・非有限は ValueError、型違いは TypeError

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_label(-0.1)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_label(float("nan"))

    def test_infinity_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_grad_norm_label(float("inf"))

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_label("1.0")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_grad_norm_label(True)


if __name__ == "__main__":
    unittest.main()
