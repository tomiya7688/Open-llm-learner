import unittest

from neo_data_sample_check import neo_data_sample_check


class TestNeoDataSampleCheck(unittest.TestCase):
    def test_normal_ok(self):
        self.assertEqual(neo_data_sample_check(5), {"ok": True, "problems": []})

    def test_boundary_one_is_ok(self):
        self.assertEqual(neo_data_sample_check(1), {"ok": True, "problems": []})

    def test_zero_is_problem(self):
        self.assertEqual(neo_data_sample_check(0), {"ok": False, "problems": ["見本がない"]})

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_sample_check(-1)

    def test_type_errors(self):
        for bad in (1.0, "1", None, True):
            with self.assertRaises(TypeError):
                neo_data_sample_check(bad)


if __name__ == "__main__":
    unittest.main()
