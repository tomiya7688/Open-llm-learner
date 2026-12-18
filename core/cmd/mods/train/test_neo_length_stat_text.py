import unittest

from neo_length_stat_text import neo_length_stat_text


class NeoLengthStatTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示を確認する

    def test_shows_one_decimal(self):
        self.assertEqual(neo_length_stat_text(12.34), "平均 12.3 文字")
        self.assertEqual(neo_length_stat_text(7), "平均 7.0 文字")

    def test_rounds_half_up_at_one_decimal(self):
        self.assertEqual(neo_length_stat_text(12.25), "平均 12.3 文字")
        self.assertEqual(neo_length_stat_text(12.24), "平均 12.2 文字")

    def test_zero(self):
        self.assertEqual(neo_length_stat_text(0), "平均 0.0 文字")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_length_stat_text(-0.1)
        with self.assertRaises(ValueError):
            neo_length_stat_text(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_length_stat_text(False)
        with self.assertRaises(TypeError):
            neo_length_stat_text("12.3")


if __name__ == "__main__":
    unittest.main()
