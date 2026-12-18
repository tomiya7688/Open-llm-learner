import unittest

from neo_train_clip_norm_check import neo_train_clip_norm_check


class NeoTrainClipNormCheckTest(unittest.TestCase):
    # 正常系: 0.0 より大きく 10.0 以下は ok を確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(
            neo_train_clip_norm_check(1.0), {"ok": True, "problems": []}
        )

    def test_upper_bound_is_ok(self):
        self.assertEqual(
            neo_train_clip_norm_check(10.0), {"ok": True, "problems": []}
        )

    def test_small_positive_is_ok(self):
        self.assertEqual(
            neo_train_clip_norm_check(0.001), {"ok": True, "problems": []}
        )

    # 異常系: 範囲外は problems に入り、型違いは TypeError になることを確認する

    def test_zero_is_not_ok(self):
        result = neo_train_clip_norm_check(0.0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_above_upper_bound_is_not_ok(self):
        result = neo_train_clip_norm_check(10.5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_is_not_ok(self):
        result = neo_train_clip_norm_check(-1.0)
        self.assertFalse(result["ok"])

    def test_nan_is_not_ok(self):
        result = neo_train_clip_norm_check(float("nan"))
        self.assertFalse(result["ok"])

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_train_clip_norm_check(1)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_train_clip_norm_check(True)


if __name__ == "__main__":
    unittest.main()
