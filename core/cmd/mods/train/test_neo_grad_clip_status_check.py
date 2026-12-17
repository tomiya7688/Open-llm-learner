import unittest

from neo_grad_clip_status_check import grad_clip_status_check


class GradClipStatusCheckTest(unittest.TestCase):
    # 正常系: 上限との比較結果を確認する

    def test_below_limit_is_ok(self):
        self.assertEqual(grad_clip_status_check(1.0, 2.0), {"ok": True, "problems": []})

    def test_equal_to_limit_is_ok(self):
        self.assertEqual(grad_clip_status_check(2.0, 2.0), {"ok": True, "problems": []})

    def test_above_limit_triggers_clip(self):
        self.assertEqual(
            grad_clip_status_check(3.0, 2.0),
            {"ok": False, "problems": ["クリップ発動"]},
        )

    def test_zero_norm_is_ok(self):
        self.assertEqual(grad_clip_status_check(0.0, 1.0), {"ok": True, "problems": []})

    def test_far_above_limit_triggers_clip(self):
        self.assertFalse(grad_clip_status_check(5.0, 1.0)["ok"])

    def test_integer_inputs_are_accepted(self):
        self.assertEqual(
            grad_clip_status_check(3, 2),
            {"ok": False, "problems": ["クリップ発動"]},
        )

    def test_small_values_are_ok(self):
        self.assertTrue(grad_clip_status_check(0.5, 0.5)["ok"])

    def test_large_limit_is_ok(self):
        self.assertTrue(grad_clip_status_check(100.0, 1000.0)["ok"])

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_norm(self):
        with self.assertRaises(ValueError):
            grad_clip_status_check(-1.0, 2.0)

    def test_rejects_zero_limit(self):
        with self.assertRaises(ValueError):
            grad_clip_status_check(1.0, 0.0)

    def test_rejects_negative_limit(self):
        with self.assertRaises(ValueError):
            grad_clip_status_check(1.0, -2.0)

    def test_rejects_infinite_limit(self):
        with self.assertRaises(ValueError):
            grad_clip_status_check(1.0, float("inf"))

    def test_rejects_nan_norm(self):
        with self.assertRaises(ValueError):
            grad_clip_status_check(float("nan"), 2.0)

    def test_rejects_bool_norm(self):
        with self.assertRaises(TypeError):
            grad_clip_status_check(True, 2.0)

    def test_rejects_bool_limit(self):
        with self.assertRaises(TypeError):
            grad_clip_status_check(1.0, False)

    def test_rejects_string_limit(self):
        with self.assertRaises(TypeError):
            grad_clip_status_check(1.0, "2.0")


if __name__ == "__main__":
    unittest.main()
