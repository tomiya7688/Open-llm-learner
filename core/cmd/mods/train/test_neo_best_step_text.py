import unittest

from neo_best_step_text import neo_best_step_text


class NeoBestStepTextTest(unittest.TestCase):
    # 正常系: 3桁区切りの表示を確認する

    def test_groups_thousands(self):
        self.assertEqual(neo_best_step_text(1200), "最良 1,200 歩")

    def test_large_number_has_multiple_separators(self):
        self.assertEqual(neo_best_step_text(1234567), "最良 1,234,567 歩")

    # 境界値: 0、区切りが付き始める 1000、区切りの無い 999 を確認する

    def test_zero(self):
        self.assertEqual(neo_best_step_text(0), "最良 0 歩")

    def test_below_first_separator(self):
        self.assertEqual(neo_best_step_text(999), "最良 999 歩")

    def test_first_separator(self):
        self.assertEqual(neo_best_step_text(1000), "最良 1,000 歩")

    # 拒否系: 型違い（bool・小数・文字列）と負の値を確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_best_step_text(True)

    def test_rejects_float_and_string(self):
        with self.assertRaises(TypeError):
            neo_best_step_text(1200.0)
        with self.assertRaises(TypeError):
            neo_best_step_text("1200")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_best_step_text(-1)
        with self.assertRaises(ValueError):
            neo_best_step_text(-1000)


if __name__ == "__main__":
    unittest.main()
