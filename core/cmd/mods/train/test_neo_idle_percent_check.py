import unittest

from neo_idle_percent_check import neo_idle_percent_check


class IdlePercentCheckTest(unittest.TestCase):
    # 正常系: 範囲内の割合は ok になることを確認する

    def test_zero_is_ok(self):
        self.assertEqual(neo_idle_percent_check(0), {"ok": True, "problems": []})

    def test_ninety_is_ok(self):
        self.assertEqual(neo_idle_percent_check(90), {"ok": True, "problems": []})

    def test_ten_is_ok(self):
        self.assertTrue(neo_idle_percent_check(10)["ok"])

    def test_fifty_is_ok(self):
        self.assertTrue(neo_idle_percent_check(50)["ok"])

    def test_one_is_ok(self):
        self.assertTrue(neo_idle_percent_check(1)["ok"])

    def test_eighty_nine_is_ok(self):
        self.assertTrue(neo_idle_percent_check(89)["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_idle_percent_check(30)["problems"], [])

    def test_seventy_is_ok(self):
        self.assertTrue(neo_idle_percent_check(70)["ok"])

    # 異常系: 範囲外と型違いを確認する

    def test_negative_is_not_ok(self):
        self.assertEqual(
            neo_idle_percent_check(-1),
            {"ok": False, "problems": ["余力の割合が範囲外"]},
        )

    def test_ninety_one_is_not_ok(self):
        self.assertFalse(neo_idle_percent_check(91)["ok"])

    def test_hundred_is_not_ok(self):
        self.assertFalse(neo_idle_percent_check(100)["ok"])

    def test_large_is_not_ok(self):
        self.assertFalse(neo_idle_percent_check(1000)["ok"])

    def test_large_negative_is_not_ok(self):
        self.assertFalse(neo_idle_percent_check(-50)["ok"])

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_idle_percent_check(10.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_idle_percent_check("10")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_idle_percent_check(True)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_idle_percent_check(None)


if __name__ == "__main__":
    unittest.main()
