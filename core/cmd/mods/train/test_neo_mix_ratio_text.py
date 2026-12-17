import unittest

from neo_mix_ratio_text import mix_ratio_line


class MixRatioLineTest(unittest.TestCase):
    # 正常系: 初出順の集計と空白の無視を確認する

    def test_counts_in_first_appearance_order(self):
        self.assertEqual(mix_ratio_line("MMMG"), "M:3 G:1")

    def test_ignores_whitespace(self):
        self.assertEqual(mix_ratio_line(" G M  M \n"), "G:1 M:2")

    # 拒否系: 不明な記号・空入力・型違いを確認する

    def test_rejects_unknown_symbol(self):
        with self.assertRaises(ValueError):
            mix_ratio_line("MX")
        with self.assertRaises(ValueError):
            mix_ratio_line("m")

    def test_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            mix_ratio_line("  ")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            mix_ratio_line(["M"])


if __name__ == "__main__":
    unittest.main()
