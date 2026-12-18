import unittest

from neo_vocab_coverage_text import neo_vocab_coverage_text


class NeoVocabCoverageTextTest(unittest.TestCase):
    # 正常系: 百分率と小数 1 桁の表示を確認する

    def test_formats_percent_with_one_decimal(self):
        self.assertEqual(neo_vocab_coverage_text(0.9523), "被覆 95.2%")
        self.assertEqual(neo_vocab_coverage_text(0.5), "被覆 50.0%")

    # 範囲境界: 0 と 1 の両端と、四捨五入の境界を確認する

    def test_boundaries(self):
        self.assertEqual(neo_vocab_coverage_text(0.0), "被覆 0.0%")
        self.assertEqual(neo_vocab_coverage_text(1), "被覆 100.0%")
        self.assertEqual(neo_vocab_coverage_text(0.9999), "被覆 100.0%")

    # 拒否系: 範囲外・非有限値と型違いを確認する

    def test_rejects_out_of_range_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_vocab_coverage_text(-0.1)
        with self.assertRaises(ValueError):
            neo_vocab_coverage_text(1.01)
        with self.assertRaises(ValueError):
            neo_vocab_coverage_text(float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_vocab_coverage_text(True)
        with self.assertRaises(TypeError):
            neo_vocab_coverage_text("0.5")


if __name__ == "__main__":
    unittest.main()
