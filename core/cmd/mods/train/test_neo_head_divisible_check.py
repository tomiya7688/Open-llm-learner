import unittest

from neo_head_divisible_check import neo_head_divisible_check


class HeadDivisibleCheckTest(unittest.TestCase):
    # 正常系: 割り切れる場合と割り切れない場合を確認する

    def test_divisible_is_ok(self):
        self.assertEqual(neo_head_divisible_check(64, 8), {"ok": True, "problems": []})

    def test_not_divisible_reports_problem(self):
        self.assertEqual(
            neo_head_divisible_check(7, 2),
            {"ok": False, "problems": ["頭の数で割り切れない"]},
        )

    # 範囲境界: 最小値 1 を確認する

    def test_minimum_boundary(self):
        self.assertEqual(neo_head_divisible_check(1, 1), {"ok": True, "problems": []})
        self.assertFalse(neo_head_divisible_check(1, 2)["ok"])

    def test_below_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_head_divisible_check(0, 1)
        with self.assertRaises(ValueError):
            neo_head_divisible_check(8, 0)

    # 型エラー: bool と非 int を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_head_divisible_check(True, 1)
        with self.assertRaises(TypeError):
            neo_head_divisible_check(8, True)
        with self.assertRaises(TypeError):
            neo_head_divisible_check(8.0, 2)
        with self.assertRaises(TypeError):
            neo_head_divisible_check(8, "2")


if __name__ == "__main__":
    unittest.main()
