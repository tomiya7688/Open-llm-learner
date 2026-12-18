import unittest

from neo_data_ratio_pct_text import neo_data_ratio_pct_text


class TestNeoDataRatioPctText(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(neo_data_ratio_pct_text(0.125), "12.5%")
        self.assertEqual(neo_data_ratio_pct_text(0.9), "90.0%")

    def test_boundaries(self):
        self.assertEqual(neo_data_ratio_pct_text(0.0), "0.0%")
        self.assertEqual(neo_data_ratio_pct_text(1.0), "100.0%")

    def test_int_accepted_as_numeric(self):
        self.assertEqual(neo_data_ratio_pct_text(1), "100.0%")

    def test_out_of_range_raises(self):
        for bad in (-0.01, 1.01):
            with self.assertRaises(ValueError):
                neo_data_ratio_pct_text(bad)

    def test_nan_raises(self):
        with self.assertRaises(ValueError):
            neo_data_ratio_pct_text(float("nan"))

    def test_type_errors(self):
        for bad in (True, "0.5", None, [0.5]):
            with self.assertRaises(TypeError):
                neo_data_ratio_pct_text(bad)


if __name__ == "__main__":
    unittest.main()
