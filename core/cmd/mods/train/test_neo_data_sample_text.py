import unittest

from neo_data_sample_text import neo_data_sample_text


class TestNeoDataSampleText(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(neo_data_sample_text(3), "見本 3 件")
        self.assertEqual(neo_data_sample_text(1234), "見本 1234 件")

    def test_zero_boundary(self):
        self.assertEqual(neo_data_sample_text(0), "見本なし")

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_sample_text(-1)

    def test_type_errors(self):
        for bad in (1.0, "3", None, True, False):
            with self.assertRaises(TypeError):
                neo_data_sample_text(bad)


if __name__ == "__main__":
    unittest.main()
