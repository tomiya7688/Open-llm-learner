import unittest

from neo_gpu_mem_ratio_check import gpu_mem_ratio_check

BAD = {"ok": False, "problems": ["GPU メモリの値が不正"]}


class GpuMemRatioCheckTest(unittest.TestCase):
    # 正常系: 使用量が総量以下で総量が正の組を確認する

    def test_partial_use_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(5, 10), {"ok": True, "problems": []})

    def test_full_use_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(10, 10), {"ok": True, "problems": []})

    def test_zero_use_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(0, 10), {"ok": True, "problems": []})

    def test_one_byte_total_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(1, 1), {"ok": True, "problems": []})

    def test_zero_use_with_one_byte_total_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(0, 1), {"ok": True, "problems": []})

    def test_large_byte_values_are_ok(self):
        self.assertEqual(gpu_mem_ratio_check(2**40, 2**41), {"ok": True, "problems": []})

    def test_small_ratio_is_ok(self):
        self.assertEqual(gpu_mem_ratio_check(3, 4), {"ok": True, "problems": []})

    def test_result_has_only_ok_and_problems_keys(self):
        self.assertEqual(set(gpu_mem_ratio_check(1, 2).keys()), {"ok", "problems"})

    # 拒否系: 使用量超過・総量ゼロ・負の値・型違いを確認する

    def test_use_over_total_is_not_ok(self):
        self.assertEqual(gpu_mem_ratio_check(11, 10), BAD)

    def test_zero_total_is_not_ok(self):
        self.assertEqual(gpu_mem_ratio_check(0, 0), BAD)

    def test_positive_use_with_zero_total_is_not_ok(self):
        self.assertEqual(gpu_mem_ratio_check(5, 0), BAD)

    def test_negative_total_is_not_ok(self):
        self.assertEqual(gpu_mem_ratio_check(0, -5), BAD)

    def test_negative_use_is_not_ok(self):
        self.assertEqual(gpu_mem_ratio_check(-1, 10), BAD)

    def test_bool_use_raises_type_error(self):
        with self.assertRaises(TypeError):
            gpu_mem_ratio_check(True, 10)

    def test_bool_total_raises_type_error(self):
        with self.assertRaises(TypeError):
            gpu_mem_ratio_check(5, True)

    def test_float_values_raise_type_error(self):
        with self.assertRaises(TypeError):
            gpu_mem_ratio_check(5.0, 10)
        with self.assertRaises(TypeError):
            gpu_mem_ratio_check(5, 10.0)

    def test_string_values_raise_type_error(self):
        with self.assertRaises(TypeError):
            gpu_mem_ratio_check("5", 10)
