import unittest

from neo_ckpt_disk_check import neo_ckpt_disk_check


class NeoCkptDiskCheckNormalTest(unittest.TestCase):
    # 正常系: 容量の合計と空き容量の比較を確認する

    def test_fits_exactly(self):
        result = neo_ckpt_disk_check(2.0, 5, 10.0)
        self.assertEqual(result, {"ok": True, "problems": []})

    def test_fits_with_room(self):
        result = neo_ckpt_disk_check(1.5, 3, 100.0)
        self.assertTrue(result["ok"])

    def test_not_fit_reports_problem(self):
        result = neo_ckpt_disk_check(2.0, 6, 10.0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_zero_size_always_fits(self):
        result = neo_ckpt_disk_check(0.0, 10, 0.0)
        self.assertEqual(result, {"ok": True, "problems": []})

    def test_single_copy_fits(self):
        result = neo_ckpt_disk_check(4.0, 1, 4.0)
        self.assertTrue(result["ok"])

    def test_int_size_accepted(self):
        result = neo_ckpt_disk_check(3, 2, 6)
        self.assertTrue(result["ok"])

    def test_problem_text_contains_need(self):
        result = neo_ckpt_disk_check(5.0, 2, 1.0)
        self.assertIn("10.000GB", result["problems"][0])

    def test_problem_text_contains_free(self):
        result = neo_ckpt_disk_check(5.0, 2, 1.0)
        self.assertIn("1.000GB", result["problems"][0])

    def test_ok_has_empty_problems(self):
        result = neo_ckpt_disk_check(1.0, 1, 2.0)
        self.assertEqual(result["problems"], [])


class NeoCkptDiskCheckErrorTest(unittest.TestCase):
    # 異常系: 型違いと範囲外を確認する

    def test_size_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_disk_check("2.0", 5, 10.0)

    def test_size_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_disk_check(True, 5, 10.0)

    def test_count_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_disk_check(2.0, 5.0, 10.0)

    def test_count_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_disk_check(2.0, True, 10.0)

    def test_free_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_disk_check(2.0, 5, None)

    def test_negative_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_disk_check(-1.0, 5, 10.0)

    def test_nan_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_disk_check(float("nan"), 5, 10.0)

    def test_count_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_disk_check(2.0, 0, 10.0)

    def test_negative_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_disk_check(2.0, 5, -1.0)

    def test_inf_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_ckpt_disk_check(2.0, 5, float("inf"))


if __name__ == "__main__":
    unittest.main()
