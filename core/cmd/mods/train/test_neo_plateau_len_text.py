import unittest

from neo_plateau_len_text import plateau_len_text


class PlateauLenTextTest(unittest.TestCase):
    # 正常系: 停滞ステップ数の表示を確認する

    def test_twelve_steps(self):
        self.assertEqual(plateau_len_text(12), "停滞 12 ステップ")

    def test_zero_steps(self):
        self.assertEqual(plateau_len_text(0), "停滞 0 ステップ")

    def test_one_step(self):
        self.assertEqual(plateau_len_text(1), "停滞 1 ステップ")

    def test_five_steps(self):
        self.assertEqual(plateau_len_text(5), "停滞 5 ステップ")

    def test_hundred_steps(self):
        self.assertEqual(plateau_len_text(100), "停滞 100 ステップ")

    def test_three_digit_steps(self):
        self.assertEqual(plateau_len_text(999), "停滞 999 ステップ")

    def test_large_steps(self):
        self.assertEqual(plateau_len_text(10**6), "停滞 1000000 ステップ")

    def test_returns_str(self):
        self.assertIsInstance(plateau_len_text(7), str)

    # 異常系: 負の値と型違いを確認する

    def test_negative_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            plateau_len_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            plateau_len_text(-100)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text(12.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text("12")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text(None)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            plateau_len_text([12])


if __name__ == "__main__":
    unittest.main()
