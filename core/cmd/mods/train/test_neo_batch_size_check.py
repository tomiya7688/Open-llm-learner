import unittest

from neo_batch_size_check import batch_size_check


class BatchSizeCheckTest(unittest.TestCase):
    # 正常系: 2 のべき乗の値は問題も注記もないことを確認する

    def test_power_of_two_has_no_problem_or_note(self):
        result = batch_size_check(32)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["note"], "")

    # 境界値: 範囲の両端と注記の付与を確認する

    def test_both_ends_of_range_are_ok(self):
        self.assertTrue(batch_size_check(1)["ok"])
        self.assertTrue(batch_size_check(4096)["ok"])

    def test_non_power_of_two_adds_note_but_stays_ok(self):
        result = batch_size_check(24)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertIn("24 は 2 のべき乗ではありません", result["note"])

    def test_out_of_range_is_problem_without_note(self):
        for width in (0, 4097):
            with self.subTest(width=width):
                result = batch_size_check(width)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertEqual(result["note"], "")

    # 拒否系: 型違いは TypeError になることを確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            batch_size_check(True)

    def test_rejects_float_str_and_none(self):
        with self.assertRaises(TypeError):
            batch_size_check(8.0)
        with self.assertRaises(TypeError):
            batch_size_check("8")
        with self.assertRaises(TypeError):
            batch_size_check(None)


if __name__ == "__main__":
    unittest.main()
