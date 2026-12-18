import unittest

from neo_data_line_length_check import neo_data_line_length_check


class NeoDataLineLengthCheckTest(unittest.TestCase):
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_data_line_length_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_data_line_length_check(10, 10), {"ok": True, "problems": []})

    def test_over_limit_has_problem(self):
        result = neo_data_line_length_check(11, 10)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_line_length_check(-1, 10)

    def test_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_line_length_check(0, 0)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_data_line_length_check(True, 10)
        with self.assertRaises(TypeError):
            neo_data_line_length_check(1, 10.0)
        with self.assertRaises(TypeError):
            neo_data_line_length_check("1", 10)


if __name__ == "__main__":
    unittest.main()
