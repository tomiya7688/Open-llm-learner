import unittest

from neo_clip_norm_check import neo_clip_norm_check


class NeoClipNormCheckTest(unittest.TestCase):
    # 正常系: 上限以下は ok、超えると問題になる

    def test_ok_for_typical_value(self):
        self.assertEqual(neo_clip_norm_check(1.0), {"ok": True, "problems": []})

    def test_ok_at_upper_bound(self):
        self.assertEqual(neo_clip_norm_check(100.0), {"ok": True, "problems": []})

    def test_problem_just_above_bound(self):
        self.assertEqual(
            neo_clip_norm_check(100.5),
            {"ok": False, "problems": ["クリップ値が大きい"]},
        )

    def test_int_is_accepted(self):
        self.assertEqual(neo_clip_norm_check(5), {"ok": True, "problems": []})

    # 範囲境界: 0 より大きい値だけを受け付ける

    def test_small_positive_is_ok(self):
        self.assertEqual(neo_clip_norm_check(1e-9), {"ok": True, "problems": []})

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_clip_norm_check(0.0)

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_clip_norm_check(-1.0)

    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_clip_norm_check(float("nan"))

    # 型エラー

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_clip_norm_check("1.0")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_clip_norm_check(True)


if __name__ == "__main__":
    unittest.main()
