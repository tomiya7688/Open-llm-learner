import unittest

from neo_dropout_range_check import neo_dropout_range_check


class DropoutRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲内は ok、範囲外は問題を 1 件返すことを確認する

    def test_inside_range_is_ok(self):
        self.assertEqual(neo_dropout_range_check(0.1), {"ok": True, "problems": []})

    def test_outside_range_reports_problem(self):
        self.assertEqual(
            neo_dropout_range_check(0.6),
            {"ok": False, "problems": ["ドロップアウト率の範囲外"]},
        )
        self.assertEqual(
            neo_dropout_range_check(-0.1),
            {"ok": False, "problems": ["ドロップアウト率の範囲外"]},
        )

    # 範囲境界: 0.0 と 0.5 は ok、その外側は問題を確認する

    def test_boundaries_are_inclusive(self):
        self.assertTrue(neo_dropout_range_check(0.0)["ok"])
        self.assertTrue(neo_dropout_range_check(0.5)["ok"])
        self.assertFalse(neo_dropout_range_check(0.5000001)["ok"])
        self.assertFalse(neo_dropout_range_check(-0.0000001)["ok"])

    def test_int_is_accepted_as_number(self):
        self.assertTrue(neo_dropout_range_check(0)["ok"])

    # 型エラー: bool・文字列・有限でない値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_dropout_range_check(True)
        with self.assertRaises(TypeError):
            neo_dropout_range_check("0.1")

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_dropout_range_check(float("nan"))
        with self.assertRaises(ValueError):
            neo_dropout_range_check(float("inf"))


if __name__ == "__main__":
    unittest.main()
