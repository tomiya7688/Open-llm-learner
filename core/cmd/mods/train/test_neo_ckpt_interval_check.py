import unittest

from neo_ckpt_interval_check import neo_ckpt_interval_check


class NeoCkptIntervalCheckTest(unittest.TestCase):
    # 正常系: 範囲内の保存間隔は ok になり、problems が空であることを確認する

    def test_accepts_typical_interval(self):
        self.assertEqual(neo_ckpt_interval_check(500), {"ok": True, "problems": []})

    # 境界値: 下限 1 と上限 1000000 は有効、そのわずか外は無効であることを確認する

    def test_accepts_both_bounds(self):
        self.assertTrue(neo_ckpt_interval_check(1)["ok"])
        self.assertTrue(neo_ckpt_interval_check(1000000)["ok"])

    def test_rejects_zero_and_just_above_upper_bound(self):
        zero = neo_ckpt_interval_check(0)
        over = neo_ckpt_interval_check(1000001)
        self.assertFalse(zero["ok"])
        self.assertFalse(over["ok"])
        self.assertEqual(len(zero["problems"]), 1)
        self.assertEqual(len(over["problems"]), 1)

    def test_negative_value_is_a_problem_not_exception(self):
        result = neo_ckpt_interval_check(-5)
        self.assertFalse(result["ok"])
        self.assertIn("1〜1000000 ステップ", result["problems"][0])

    # 型エラー: float と bool、文字列は TypeError になることを確認する

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_interval_check(500.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_interval_check(True)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_ckpt_interval_check("500")


if __name__ == "__main__":
    unittest.main()
