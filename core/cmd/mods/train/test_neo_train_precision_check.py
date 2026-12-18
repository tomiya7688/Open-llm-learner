import unittest

from neo_train_precision_check import neo_train_precision_check


class TestNeoTrainPrecisionCheck(unittest.TestCase):
    def test_known_precisions_are_ok(self):
        for value in ("fp32", "fp16", "bf16"):
            with self.subTest(value=value):
                self.assertEqual(neo_train_precision_check(value), {"ok": True, "problems": []})

    def test_unknown_value_is_reported_as_problem(self):
        result = neo_train_precision_check("int8")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_case_mismatch_is_reported_as_problem(self):
        self.assertFalse(neo_train_precision_check("FP32")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_precision_check(32)


if __name__ == "__main__":
    unittest.main()
