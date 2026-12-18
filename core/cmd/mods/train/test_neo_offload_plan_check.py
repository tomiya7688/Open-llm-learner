import unittest

from neo_offload_plan_check import neo_offload_plan_check


class NeoOffloadPlanCheckTest(unittest.TestCase):
    # 正常系: 載る場合と退避先がある場合を確認する

    def test_fits_without_offload(self):
        self.assertEqual(neo_offload_plan_check(4.0, 8.0, "none"), {"ok": True, "problems": []})

    def test_too_large_without_offload_needs_eviction(self):
        self.assertEqual(
            neo_offload_plan_check(9.0, 8.0, "none"),
            {"ok": False, "problems": ["退避が必要"]},
        )

    def test_too_large_with_offload_target_is_ok(self):
        self.assertEqual(neo_offload_plan_check(9.0, 8.0, "cpu"), {"ok": True, "problems": []})
        self.assertEqual(neo_offload_plan_check(9.0, 8.0, "disk"), {"ok": True, "problems": []})

    # 範囲境界: 同じ大きさは載るとして扱う

    def test_equal_size_fits(self):
        self.assertTrue(neo_offload_plan_check(8.0, 8.0, "none")["ok"])

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_offload_plan_check(True, 8.0, "none")
        with self.assertRaises(TypeError):
            neo_offload_plan_check(4.0, 8.0, None)

    def test_rejects_unknown_offload_and_bad_numbers(self):
        with self.assertRaises(ValueError):
            neo_offload_plan_check(4.0, 8.0, "ssd")
        with self.assertRaises(ValueError):
            neo_offload_plan_check(-4.0, 8.0, "none")


if __name__ == "__main__":
    unittest.main()
