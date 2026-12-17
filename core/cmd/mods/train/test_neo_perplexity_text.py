import math
import unittest

from neo_perplexity_text import neo_perplexity_text


class NeoPerplexityTextTest(unittest.TestCase):
    # 正常系: exp の結果を小数2桁で表示することを確認する

    def test_formats_two_decimal_places(self):
        self.assertEqual(neo_perplexity_text(math.log(3.42)), "パープレキシティ 3.42")

    def test_one_point_zero_is_e(self):
        self.assertEqual(neo_perplexity_text(1.0), "パープレキシティ 2.72")

    def test_accepts_int_zero(self):
        self.assertEqual(neo_perplexity_text(0), "パープレキシティ 1.00")

    # 境界値: 上限 50 の扱いを確認する

    def test_accepts_upper_bound(self):
        result = neo_perplexity_text(50)
        self.assertTrue(result.startswith("パープレキシティ 5184705528587072"))

    def test_rejects_just_over_upper_bound(self):
        with self.assertRaises(ValueError):
            neo_perplexity_text(50.0001)

    # 拒否系: 型違い（bool を含む）と値の範囲外を確認する

    def test_rejects_bool_and_string(self):
        with self.assertRaises(TypeError):
            neo_perplexity_text(True)
        with self.assertRaises(TypeError):
            neo_perplexity_text("1.0")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_perplexity_text(-0.1)

    def test_rejects_nan_and_infinity(self):
        with self.assertRaises(ValueError):
            neo_perplexity_text(float("nan"))
        with self.assertRaises(ValueError):
            neo_perplexity_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
