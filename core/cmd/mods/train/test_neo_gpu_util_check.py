import unittest

from neo_gpu_util_check import neo_gpu_util_check


class NeoGpuUtilCheckTest(unittest.TestCase):
    # 正常系: 混雑の判定と返り値の形を確認する

    def test_zero_is_ok(self):
        self.assertEqual(neo_gpu_util_check(0), {"ok": True, "problems": []})

    def test_below_threshold_is_ok(self):
        self.assertEqual(neo_gpu_util_check(89), {"ok": True, "problems": []})

    def test_threshold_is_congested(self):
        self.assertEqual(
            neo_gpu_util_check(90), {"ok": False, "problems": ["GPU が混雑"]}
        )

    def test_hundred_is_congested(self):
        self.assertEqual(
            neo_gpu_util_check(100), {"ok": False, "problems": ["GPU が混雑"]}
        )

    def test_middle_value_is_ok(self):
        self.assertTrue(neo_gpu_util_check(50)["ok"])

    def test_ninety_five_is_congested(self):
        self.assertFalse(neo_gpu_util_check(95)["ok"])

    def test_one_is_ok(self):
        self.assertEqual(neo_gpu_util_check(1), {"ok": True, "problems": []})

    def test_result_has_only_ok_and_problems(self):
        self.assertEqual(set(neo_gpu_util_check(10)), {"ok", "problems"})

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_above_range(self):
        with self.assertRaises(ValueError):
            neo_gpu_util_check(101)

    def test_rejects_far_above_range(self):
        with self.assertRaises(ValueError):
            neo_gpu_util_check(150)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_gpu_util_check(-1)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_gpu_util_check(90.0)
        with self.assertRaises(TypeError):
            neo_gpu_util_check(50.5)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_gpu_util_check(True)
        with self.assertRaises(TypeError):
            neo_gpu_util_check(False)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_gpu_util_check("90")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_gpu_util_check(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_gpu_util_check([90])


if __name__ == "__main__":
    unittest.main()
