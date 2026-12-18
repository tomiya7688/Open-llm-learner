import unittest

from neo_model_fit_label import neo_model_fit_label


class NeoModelFitLabelTest(unittest.TestCase):
    # 正常系: 0.5 倍以下は快適、0.9 倍以下はぎりぎり、超えると不足を確認する

    def test_comfortable_when_half_or_less(self):
        self.assertEqual(neo_model_fit_label(4.0, 16.0), "快適")
        self.assertEqual(neo_model_fit_label(8.0, 16.0), "快適")

    def test_tight_between_half_and_ninety_percent(self):
        self.assertEqual(neo_model_fit_label(8.5, 16.0), "ぎりぎり")
        self.assertEqual(neo_model_fit_label(14.4, 16.0), "ぎりぎり")

    def test_insufficient_over_ninety_percent(self):
        self.assertEqual(neo_model_fit_label(15.0, 16.0), "不足")

    def test_boundaries_go_to_lower_band(self):
        self.assertEqual(neo_model_fit_label(5, 10), "快適")
        self.assertEqual(neo_model_fit_label(9, 10), "ぎりぎり")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_model_fit_label(-1.0, 16.0)
        with self.assertRaises(ValueError):
            neo_model_fit_label(4.0, 0)
        with self.assertRaises(ValueError):
            neo_model_fit_label(4.0, float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_fit_label(True, 16.0)
        with self.assertRaises(TypeError):
            neo_model_fit_label(4.0, "16")


if __name__ == "__main__":
    unittest.main()
