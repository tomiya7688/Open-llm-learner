import unittest

from neo_rounding_digits_check import rounding_digits_check


class RoundingDigitsCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界値を確認する

    def test_accepts_zero(self):
        self.assertEqual(rounding_digits_check(0), {"ok": True, "problems": []})

    def test_accepts_six(self):
        self.assertEqual(rounding_digits_check(6), {"ok": True, "problems": []})

    def test_accepts_three(self):
        self.assertEqual(rounding_digits_check(3), {"ok": True, "problems": []})

    def test_accepts_one(self):
        self.assertTrue(rounding_digits_check(1)["ok"])

    def test_accepts_five(self):
        self.assertTrue(rounding_digits_check(5)["ok"])

    def test_accepts_two(self):
        self.assertTrue(rounding_digits_check(2)["ok"])

    def test_accepts_four(self):
        self.assertTrue(rounding_digits_check(4)["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(rounding_digits_check(4)["problems"], [])

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        self.assertEqual(
            rounding_digits_check(-1), {"ok": False, "problems": ["桁数が範囲外"]}
        )

    def test_rejects_seven(self):
        self.assertEqual(
            rounding_digits_check(7), {"ok": False, "problems": ["桁数が範囲外"]}
        )

    def test_rejects_large_value(self):
        self.assertFalse(rounding_digits_check(100)["ok"])

    def test_rejects_very_negative(self):
        self.assertFalse(rounding_digits_check(-100)["ok"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            rounding_digits_check(True)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            rounding_digits_check(2.0)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            rounding_digits_check("2")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            rounding_digits_check(None)


if __name__ == "__main__":
    unittest.main()
