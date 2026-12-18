import unittest

from neo_train_eval_every_check import neo_train_eval_every_check


class TestNeoTrainEvalEveryCheck(unittest.TestCase):
    def test_typical_value_is_ok(self):
        self.assertEqual(neo_train_eval_every_check(500), {"ok": True, "problems": []})

    def test_boundaries_are_ok(self):
        self.assertTrue(neo_train_eval_every_check(1)["ok"])
        self.assertTrue(neo_train_eval_every_check(100000)["ok"])

    def test_zero_is_reported_as_problem(self):
        result = neo_train_eval_every_check(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_above_max_is_reported_as_problem(self):
        result = neo_train_eval_every_check(100001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_eval_every_check("500")
        with self.assertRaises(TypeError):
            neo_train_eval_every_check(True)


if __name__ == "__main__":
    unittest.main()
