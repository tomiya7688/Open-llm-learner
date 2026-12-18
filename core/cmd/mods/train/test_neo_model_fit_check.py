import unittest

from neo_model_fit_check import neo_model_fit_check


class NeoModelFitCheckTest(unittest.TestCase):
    # 正常系: 収まる場合と収まらない場合を確認する

    def test_fits_when_model_is_smaller(self):
        self.assertEqual(neo_model_fit_check(4.0, 8.0), {"ok": True, "problems": []})

    def test_does_not_fit_when_model_is_larger(self):
        self.assertEqual(
            neo_model_fit_check(9.5, 8.0),
            {"ok": False, "problems": ["モデルが載らない"]},
        )

    # 範囲境界: 同じ値は収まるとして扱う

    def test_equal_sizes_fit(self):
        self.assertEqual(neo_model_fit_check(8.0, 8.0), {"ok": True, "problems": []})

    def test_zero_values_are_allowed(self):
        self.assertTrue(neo_model_fit_check(0, 0)["ok"])

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_fit_check(True, 8.0)
        with self.assertRaises(TypeError):
            neo_model_fit_check(4.0, "8")

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_model_fit_check(-1.0, 8.0)
        with self.assertRaises(ValueError):
            neo_model_fit_check(4.0, float("nan"))


if __name__ == "__main__":
    unittest.main()
