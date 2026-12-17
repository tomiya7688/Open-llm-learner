import unittest

from neo_throughput_compare_text import neo_throughput_compare_text


class NeoThroughputCompareTextTest(unittest.TestCase):
    # 正常系: 増減・同値・四捨五入の表示を確認する

    def test_increase(self):
        self.assertEqual(neo_throughput_compare_text(100.0, 112.0), "+12%")

    def test_decrease(self):
        self.assertEqual(neo_throughput_compare_text(100.0, 95.0), "-5%")

    def test_equal_is_plus_minus_zero(self):
        self.assertEqual(neo_throughput_compare_text(100.0, 100.0), "±0%")

    def test_small_change_rounds_to_zero(self):
        self.assertEqual(neo_throughput_compare_text(100.0, 100.4), "±0%")
        self.assertEqual(neo_throughput_compare_text(100.0, 99.6), "±0%")

    def test_rounds_half_up_for_increase(self):
        self.assertEqual(neo_throughput_compare_text(200.0, 201.0), "+1%")

    def test_rounds_half_away_from_zero_for_decrease(self):
        self.assertEqual(neo_throughput_compare_text(1000.0, 995.0), "-1%")

    def test_double_is_plus_hundred(self):
        self.assertEqual(neo_throughput_compare_text(50, 100), "+100%")

    def test_int_inputs(self):
        self.assertEqual(neo_throughput_compare_text(4, 3), "-25%")

    # 拒否系: 基準の範囲・非有限・型違いを確認する

    def test_rejects_zero_base(self):
        with self.assertRaises(ValueError):
            neo_throughput_compare_text(0.0, 10.0)

    def test_rejects_negative_base(self):
        with self.assertRaises(ValueError):
            neo_throughput_compare_text(-1.0, 10.0)

    def test_rejects_nan_base(self):
        with self.assertRaises(ValueError):
            neo_throughput_compare_text(float("nan"), 10.0)

    def test_rejects_infinite_value(self):
        with self.assertRaises(ValueError):
            neo_throughput_compare_text(10.0, float("inf"))

    def test_rejects_infinite_base(self):
        with self.assertRaises(ValueError):
            neo_throughput_compare_text(float("inf"), 10.0)

    def test_rejects_bool_base(self):
        with self.assertRaises(TypeError):
            neo_throughput_compare_text(True, 10.0)

    def test_rejects_bool_value(self):
        with self.assertRaises(TypeError):
            neo_throughput_compare_text(10.0, False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_throughput_compare_text("10", 12.0)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_throughput_compare_text(10.0, None)


if __name__ == "__main__":
    unittest.main()
