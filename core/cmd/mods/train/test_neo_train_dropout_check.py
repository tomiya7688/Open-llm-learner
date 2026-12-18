import unittest

from neo_train_dropout_check import neo_train_dropout_check


class NeoTrainDropoutCheckTest(unittest.TestCase):
    # 0.0 以上 0.5 以下なら ok になることを確かめる
    def test_accepts_inclusive_range(self):
        self.assertEqual(neo_train_dropout_check(0.0), {"ok": True, "problems": []})
        self.assertEqual(neo_train_dropout_check(0.5), {"ok": True, "problems": []})
        self.assertTrue(neo_train_dropout_check(0.1)["ok"])

    # 範囲外は ok にならず problems に記録されることを確かめる
    def test_reports_out_of_range_in_problems(self):
        for bad in (-0.1, 0.51, 2.0):
            with self.subTest(value=bad):
                result = neo_train_dropout_check(bad)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # NaN は範囲内ではないので問題になることを確かめる
    def test_nan_is_a_problem(self):
        self.assertFalse(neo_train_dropout_check(float("nan"))["ok"])

    # 型違いは TypeError になることを確かめる
    def test_rejects_wrong_type_with_type_error(self):
        for bad in ("0.1", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_train_dropout_check(bad)

    # bool を数として扱わず拒否することを確かめる
    def test_rejects_bool_as_number(self):
        with self.assertRaises(TypeError):
            neo_train_dropout_check(True)


if __name__ == "__main__":
    unittest.main()
