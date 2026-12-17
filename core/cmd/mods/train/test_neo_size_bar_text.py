import unittest

from neo_size_bar_text import size_bar_text


class SizeBarTextTest(unittest.TestCase):
    # 正常系: 割合ごとの棒の形を確認する

    def test_zero_is_all_empty(self):
        self.assertEqual(size_bar_text(0.0), "░░░░░░░░░░")

    def test_one_is_all_filled(self):
        self.assertEqual(size_bar_text(1.0), "██████████")

    def test_half_is_five_cells(self):
        self.assertEqual(size_bar_text(0.5), "█████░░░░░")

    def test_twenty_percent_is_two_cells(self):
        self.assertEqual(size_bar_text(0.2), "██░░░░░░░░")

    def test_quarter_rounds_half_up_to_three_cells(self):
        self.assertEqual(size_bar_text(0.25), "███░░░░░░░")

    def test_small_ratio_below_half_cell_is_empty(self):
        self.assertEqual(size_bar_text(0.04), "░░░░░░░░░░")

    def test_small_ratio_above_half_cell_is_one_cell(self):
        self.assertEqual(size_bar_text(0.06), "█░░░░░░░░░")

    def test_int_zero_and_one_are_accepted(self):
        self.assertEqual(size_bar_text(0), "░░░░░░░░░░")
        self.assertEqual(size_bar_text(1), "██████████")

    # 拒否系: 範囲外・非有限・型違いを確認する

    def test_rejects_below_zero(self):
        with self.assertRaises(ValueError):
            size_bar_text(-0.01)

    def test_rejects_above_one(self):
        with self.assertRaises(ValueError):
            size_bar_text(1.01)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            size_bar_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            size_bar_text(float("inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            size_bar_text(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            size_bar_text("0.5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            size_bar_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            size_bar_text([0.5])


if __name__ == "__main__":
    unittest.main()
