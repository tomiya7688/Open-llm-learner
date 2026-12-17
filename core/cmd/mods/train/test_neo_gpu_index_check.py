import unittest

from neo_gpu_index_check import check_gpu_index


class GpuIndexCheckTest(unittest.TestCase):
    # 正常系: 範囲内の番号は ok になり、問題は空になる

    def test_accepts_middle_index(self):
        self.assertEqual(check_gpu_index(7), {"ok": True, "problems": []})

    # 境界値: 0 と 15 はどちらも有効、その外側は問題になる

    def test_accepts_lower_bound_zero(self):
        self.assertEqual(check_gpu_index(0), {"ok": True, "problems": []})

    def test_accepts_upper_bound_fifteen(self):
        self.assertEqual(check_gpu_index(15), {"ok": True, "problems": []})

    def test_minus_one_is_problem(self):
        result = check_gpu_index(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_sixteen_is_problem(self):
        result = check_gpu_index(16)
        self.assertFalse(result["ok"])
        self.assertIn("16", result["problems"][0])

    def test_large_index_is_problem_not_exception(self):
        self.assertFalse(check_gpu_index(100)["ok"])

    # 型エラー系: int 以外（bool を含む）は TypeError

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_gpu_index(True)

    def test_float_and_str_raise_type_error(self):
        for value in (1.0, "1"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_gpu_index(value)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_gpu_index(None)


if __name__ == "__main__":
    unittest.main()
