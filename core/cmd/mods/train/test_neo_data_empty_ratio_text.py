import unittest

from neo_data_empty_ratio_text import neo_data_empty_ratio_text


class NeoDataEmptyRatioTextTest(unittest.TestCase):
    def test_exact_percent(self):
        self.assertEqual(neo_data_empty_ratio_text(0, 10), "空 0%")
        self.assertEqual(neo_data_empty_ratio_text(5, 10), "空 50%")
        self.assertEqual(neo_data_empty_ratio_text(10, 10), "空 100%")

    def test_rounds_half_up(self):
        # 1/8 = 12.5% は 13% に切り上げる
        self.assertEqual(neo_data_empty_ratio_text(1, 8), "空 13%")
        # 1/3 = 33.33% は 33% に丸める
        self.assertEqual(neo_data_empty_ratio_text(1, 3), "空 33%")
        # 2/3 = 66.67% は 67% に丸める
        self.assertEqual(neo_data_empty_ratio_text(2, 3), "空 67%")

    def test_empty_greater_than_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_empty_ratio_text(11, 10)

    def test_range_errors(self):
        with self.assertRaises(ValueError):
            neo_data_empty_ratio_text(-1, 10)
        with self.assertRaises(ValueError):
            neo_data_empty_ratio_text(0, 0)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_text(True, 10)
        with self.assertRaises(TypeError):
            neo_data_empty_ratio_text(1, 10.0)


if __name__ == "__main__":
    unittest.main()
