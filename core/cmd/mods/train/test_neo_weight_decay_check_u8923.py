import unittest

from neo_weight_decay_check_u8923 import neo_weight_decay_check_u8923


class WeightDecayCheckTest(unittest.TestCase):
    # 正常系: 上限以下は ok、超えたら問題を返すことを確認する

    def test_small_value_is_ok(self):
        self.assertEqual(
            neo_weight_decay_check_u8923(0.01), {"ok": True, "problems": []}
        )

    def test_large_value_reports_problem(self):
        self.assertEqual(
            neo_weight_decay_check_u8923(2.5),
            {"ok": False, "problems": ["重み減衰が大きすぎる"]},
        )

    # 範囲境界: 0 と 1.0 は ok、1.0 を少しでも超えると問題を確認する

    def test_boundaries(self):
        self.assertTrue(neo_weight_decay_check_u8923(0)["ok"])
        self.assertTrue(neo_weight_decay_check_u8923(1.0)["ok"])
        self.assertFalse(neo_weight_decay_check_u8923(1.0000001)["ok"])

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_weight_decay_check_u8923(-0.1)

    def test_nonfinite_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_weight_decay_check_u8923(float("nan"))
        with self.assertRaises(ValueError):
            neo_weight_decay_check_u8923(float("inf"))

    # 型エラー: bool と文字列を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_weight_decay_check_u8923(False)
        with self.assertRaises(TypeError):
            neo_weight_decay_check_u8923("0.1")


if __name__ == "__main__":
    unittest.main()
