import unittest

from neo_data_line_count_check import neo_data_line_count_check


class NeoDataLineCountCheckTest(unittest.TestCase):
    def test_bounds_are_ok(self):
        self.assertEqual(neo_data_line_count_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_data_line_count_check(10000000), {"ok": True, "problems": []})

    def test_over_max_has_problem(self):
        result = neo_data_line_count_check(10000001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_has_problem(self):
        result = neo_data_line_count_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_type_errors(self):
        for bad in (1.0, "1", None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_data_line_count_check(bad)


if __name__ == "__main__":
    unittest.main()
