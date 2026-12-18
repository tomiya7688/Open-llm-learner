import unittest

from neo_train_count_text import neo_train_count_text


class NeoTrainCountTextTest(unittest.TestCase):
    # 正常系: 割合の積と切り捨て、表示を確認する

    def test_eighty_percent(self):
        self.assertEqual(neo_train_count_text(100, 0.8), "学習 80 件")

    def test_zero_ratio(self):
        self.assertEqual(neo_train_count_text(10, 0.0), "学習 0 件")

    def test_full_ratio(self):
        self.assertEqual(neo_train_count_text(10, 1.0), "学習 10 件")

    def test_zero_total(self):
        self.assertEqual(neo_train_count_text(0, 0.5), "学習 0 件")

    def test_floors_fraction(self):
        # 3.5 は切り捨てて 3 件
        self.assertEqual(neo_train_count_text(7, 0.5), "学習 3 件")

    def test_float_error_does_not_drop_count(self):
        # 100 × 0.29 を float で計算すると 28.999… になるため Decimal で扱う
        self.assertEqual(neo_train_count_text(100, 0.29), "学習 29 件")

    def test_three_digit_ratio(self):
        self.assertEqual(neo_train_count_text(1000, 0.333), "学習 333 件")

    def test_int_ratio_one(self):
        self.assertEqual(neo_train_count_text(5, 1), "学習 5 件")

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative_total(self):
        with self.assertRaises(ValueError):
            neo_train_count_text(-1, 0.5)

    def test_rejects_ratio_above_one(self):
        with self.assertRaises(ValueError):
            neo_train_count_text(10, 1.01)

    def test_rejects_negative_ratio(self):
        with self.assertRaises(ValueError):
            neo_train_count_text(10, -0.1)

    def test_rejects_nan_ratio(self):
        with self.assertRaises(ValueError):
            neo_train_count_text(10, float("nan"))

    def test_rejects_float_total(self):
        with self.assertRaises(TypeError):
            neo_train_count_text(10.0, 0.5)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            neo_train_count_text(True, 0.5)

    def test_rejects_string_ratio(self):
        with self.assertRaises(TypeError):
            neo_train_count_text(10, "0.5")

    def test_rejects_bool_ratio(self):
        with self.assertRaises(TypeError):
            neo_train_count_text(10, True)


if __name__ == "__main__":
    unittest.main()
