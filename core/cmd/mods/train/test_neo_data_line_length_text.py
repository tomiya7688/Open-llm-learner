import unittest

from neo_data_line_length_text import neo_data_line_length_text


class NeoDataLineLengthTextTest(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(neo_data_line_length_text(0), "0 文字")

    def test_positive(self):
        self.assertEqual(neo_data_line_length_text(80), "80 文字")

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_line_length_text(-1)

    def test_type_errors(self):
        for bad in (1.5, "1", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_data_line_length_text(bad)


if __name__ == "__main__":
    unittest.main()
