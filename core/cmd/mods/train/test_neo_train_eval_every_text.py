import unittest

from neo_train_eval_every_text import neo_train_eval_every_text


class TestNeoTrainEvalEveryText(unittest.TestCase):
    def test_typical_value(self):
        self.assertEqual(neo_train_eval_every_text(500), "500 手ごとに評価")

    def test_boundaries_are_accepted(self):
        self.assertEqual(neo_train_eval_every_text(1), "1 手ごとに評価")
        self.assertEqual(neo_train_eval_every_text(100000), "100000 手ごとに評価")

    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_train_eval_every_text(0)
        with self.assertRaises(ValueError):
            neo_train_eval_every_text(100001)

    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_eval_every_text("500")
        with self.assertRaises(TypeError):
            neo_train_eval_every_text(False)


if __name__ == "__main__":
    unittest.main()
