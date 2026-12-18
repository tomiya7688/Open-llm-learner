import unittest

from neo_bench_score_text import neo_bench_score_text


class NeoBenchScoreTextTest(unittest.TestCase):
    # 正常系: 小数 3 桁の書式と範囲の両端を確認する

    def test_basic_score(self):
        self.assertEqual(neo_bench_score_text(0.123), "スコア 0.123")

    def test_rounds_to_three_decimals(self):
        self.assertEqual(neo_bench_score_text(0.98765), "スコア 0.988")

    def test_lower_bound_zero(self):
        self.assertEqual(neo_bench_score_text(0.0), "スコア 0.000")

    def test_upper_bound_one(self):
        self.assertEqual(neo_bench_score_text(1.0), "スコア 1.000")

    def test_integer_zero_is_accepted(self):
        self.assertEqual(neo_bench_score_text(0), "スコア 0.000")

    def test_integer_one_is_accepted(self):
        self.assertEqual(neo_bench_score_text(1), "スコア 1.000")

    def test_small_value(self):
        self.assertEqual(neo_bench_score_text(0.0004), "スコア 0.000")

    def test_value_just_below_one(self):
        self.assertEqual(neo_bench_score_text(0.9999), "スコア 1.000")

    # 異常系: 型違い・範囲外・有限でない値を確認する

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_bench_score_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_bench_score_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_bench_score_text("0.5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_bench_score_text(None)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_bench_score_text(-0.1)

    def test_rejects_above_one(self):
        with self.assertRaises(ValueError):
            neo_bench_score_text(1.01)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_bench_score_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            neo_bench_score_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
