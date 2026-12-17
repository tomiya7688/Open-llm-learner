import unittest

from neo_timeout_check import timeout_check


class TimeoutCheckTest(unittest.TestCase):
    # 正常系: 範囲内の int と float は問題なしとして返すことを確認する

    def test_int_in_range_is_ok(self):
        self.assertEqual(timeout_check(60), {"ok": True, "problems": []})

    def test_float_in_range_is_ok(self):
        self.assertEqual(timeout_check(1.5), {"ok": True, "problems": []})

    # 境界値: 1 と 3600 は範囲内、その外側は問題として返すことを確認する

    def test_bounds_are_ok(self):
        self.assertTrue(timeout_check(1)["ok"])
        self.assertTrue(timeout_check(3600.0)["ok"])

    def test_just_outside_bounds_is_reported(self):
        self.assertFalse(timeout_check(0.9)["ok"])
        result = timeout_check(3601)
        self.assertFalse(result["ok"])
        self.assertIn("3600 以下", result["problems"][0])

    # 非有限: NaN と無限大は problems に入ることを確認する

    def test_nonfinite_is_reported(self):
        result = timeout_check(float("nan"))
        self.assertFalse(result["ok"])
        self.assertIn("有限", result["problems"][0])
        self.assertFalse(timeout_check(float("inf"))["ok"])

    # 型エラー: bool と文字列を拒否することを確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            timeout_check(True)

    def test_rejects_string_and_none(self):
        with self.assertRaises(TypeError):
            timeout_check("60")
        with self.assertRaises(TypeError):
            timeout_check(None)


if __name__ == "__main__":
    unittest.main()
