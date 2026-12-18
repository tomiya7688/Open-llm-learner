import unittest

from neo_batch_mem_check import neo_batch_mem_check


class NeoBatchMemCheckTest(unittest.TestCase):
    # 正常系: 収まる場合と境界の判定を確認する

    def test_fits_returns_ok(self):
        self.assertEqual(neo_batch_mem_check(2, 100.0, 300.0), {"ok": True, "problems": []})

    def test_exact_fit_is_ok(self):
        self.assertTrue(neo_batch_mem_check(4, 2.5, 10.0)["ok"])

    def test_zero_size_is_ok(self):
        self.assertTrue(neo_batch_mem_check(1, 0.0, 0.0)["ok"])

    def test_int_arguments_are_accepted(self):
        self.assertTrue(neo_batch_mem_check(3, 2, 6)["ok"])

    def test_large_free_memory_is_ok(self):
        self.assertTrue(neo_batch_mem_check(8, 512.0, 1.0e6)["ok"])

    def test_one_batch_is_checked(self):
        self.assertTrue(neo_batch_mem_check(1, 50.0, 50.0)["ok"])

    def test_result_has_problems_list(self):
        result = neo_batch_mem_check(1, 1.0, 1.0)
        self.assertEqual(result["problems"], [])

    def test_fractional_free_memory_is_ok(self):
        self.assertTrue(neo_batch_mem_check(2, 0.25, 0.5)["ok"])

    # 異常系: 不足と型違い、範囲外を確認する

    def test_shortage_returns_not_ok_with_problem(self):
        result = neo_batch_mem_check(3, 100.0, 200.0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_just_over_limit_is_not_ok(self):
        self.assertFalse(neo_batch_mem_check(1, 10.01, 10.0)["ok"])

    def test_rejects_bool_batches(self):
        with self.assertRaises(TypeError):
            neo_batch_mem_check(True, 1.0, 1.0)

    def test_rejects_float_batches(self):
        with self.assertRaises(TypeError):
            neo_batch_mem_check(2.0, 1.0, 1.0)

    def test_rejects_bool_size(self):
        with self.assertRaises(TypeError):
            neo_batch_mem_check(1, True, 1.0)

    def test_rejects_non_numeric_free(self):
        with self.assertRaises(TypeError):
            neo_batch_mem_check(1, 1.0, "8")

    def test_rejects_batches_below_one(self):
        with self.assertRaises(ValueError):
            neo_batch_mem_check(0, 1.0, 1.0)

    def test_rejects_negative_or_nonfinite_values(self):
        with self.assertRaises(ValueError):
            neo_batch_mem_check(1, -1.0, 1.0)
        with self.assertRaises(ValueError):
            neo_batch_mem_check(1, 1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
