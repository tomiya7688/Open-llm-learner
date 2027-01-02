import unittest

import judgment_rule as jr


# 集計規則の試験。多数決・閾値の境界・同点・不正な入力を確かめる。
class JudgeTest(unittest.TestCase):
    def test_majority_wins(self):
        self.assertEqual(jr.judge(["a", "a", "b"]), "a")

    def test_exactly_threshold_is_undecided(self):
        self.assertEqual(jr.judge(["a", "a", "b", "b"]), "保留")

    def test_tie_is_undecided(self):
        self.assertEqual(jr.judge(["a", "b"], threshold=0.0), "保留")

    def test_above_custom_threshold_wins(self):
        self.assertEqual(jr.judge(["a", "a", "a", "b"], threshold=0.7), "a")

    def test_empty_is_refused(self):
        with self.assertRaises(ValueError):
            jr.judge([])

    def test_empty_label_is_refused(self):
        with self.assertRaises(ValueError):
            jr.judge(["a", ""])

    def test_bad_threshold_is_refused(self):
        with self.assertRaises(ValueError):
            jr.judge(["a"], threshold=1.0)


if __name__ == "__main__":
    unittest.main()
