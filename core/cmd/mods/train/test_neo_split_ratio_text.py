import unittest

from neo_split_ratio_text import split_ratio_text


class SplitRatioTextTest(unittest.TestCase):
    # 正常系: 代表的な割合が学習と検証の整数比になることを確認する

    def test_twenty_percent_gives_eight_to_two(self):
        self.assertEqual(split_ratio_text(0.2), "学習 8 : 検証 2")

    def test_fifty_percent_gives_five_to_five(self):
        self.assertEqual(split_ratio_text(0.5), "学習 5 : 検証 5")

    def test_half_rounds_up(self):
        # 0.25 × 10 = 2.5 は切り上げて 3 にする（偶数丸めにしない）
        self.assertEqual(split_ratio_text(0.25), "学習 7 : 検証 3")

    def test_float_error_does_not_break_rounding(self):
        # 0.15 × 10 の誤差があっても 1.5 として切り上げ、検証は 2 になる
        self.assertEqual(split_ratio_text(0.15), "学習 8 : 検証 2")

    # 境界値: 下限では検証を最低 1 件にすることを確認する

    def test_minimum_gives_at_least_one_validation_part(self):
        self.assertEqual(split_ratio_text(0.01), "学習 9 : 検証 1")

    def test_below_half_step_rounds_down_to_minimum(self):
        self.assertEqual(split_ratio_text(0.04), "学習 9 : 検証 1")

    def test_integer_input_is_value_error_not_type_error(self):
        # 1 は int だが範囲外なので、型エラーではなく値エラーにする
        with self.assertRaises(ValueError):
            split_ratio_text(1)

    # 値エラーと型エラー: 範囲外・非有限・型違いを拒否することを確認する

    def test_out_of_range_is_value_error(self):
        for value in (0.0, 0.009, 0.51, -0.2):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    split_ratio_text(value)

    def test_nan_and_infinity_are_value_errors(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    split_ratio_text(value)

    def test_bool_and_str_are_type_errors(self):
        # True は 1.0 とみなさず、型違いとして拒否する
        for value in (True, "0.2", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    split_ratio_text(value)


if __name__ == "__main__":
    unittest.main()
