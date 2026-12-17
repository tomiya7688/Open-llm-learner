import unittest

from neo_retry_count_check import retry_count_check


class RetryCountCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は問題なしとして返すことを確認する

    def test_middle_value_is_ok(self):
        self.assertEqual(retry_count_check(3), {"ok": True, "problems": []})

    # 境界値: 0 と 10 は範囲内として扱うことを確認する

    def test_lower_and_upper_bounds_are_ok(self):
        self.assertEqual(retry_count_check(0), {"ok": True, "problems": []})
        self.assertEqual(retry_count_check(10), {"ok": True, "problems": []})

    # 範囲外: 問題の説明を problems に入れることを確認する

    def test_below_range_is_reported(self):
        result = retry_count_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("0 以上", result["problems"][0])

    def test_above_range_is_reported(self):
        result = retry_count_check(11)
        self.assertFalse(result["ok"])
        self.assertIn("10 以下", result["problems"][0])

    # 型エラー: bool と float を拒否することを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            retry_count_check(True)
        with self.assertRaises(TypeError):
            retry_count_check(2.0)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            retry_count_check("3")


if __name__ == "__main__":
    unittest.main()
