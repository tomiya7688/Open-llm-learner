import unittest

from neo_warmup_ratio_check import neo_warmup_ratio_check


class NeoWarmupRatioCheckTest(unittest.TestCase):
    # 正常系: 範囲内の割合は ok になることを確認する

    def test_typical_ratio_is_ok(self):
        self.assertEqual(neo_warmup_ratio_check(0.05), {"ok": True, "problems": []})

    # 境界値: 0.0（ウォームアップなし）と 0.3 は有効、0.3 を超えると無効であることを確認する

    def test_zero_means_no_warmup_and_is_ok(self):
        self.assertTrue(neo_warmup_ratio_check(0.0)["ok"])

    def test_accepts_upper_bound(self):
        self.assertTrue(neo_warmup_ratio_check(0.3)["ok"])

    def test_rejects_just_above_upper_bound(self):
        result = neo_warmup_ratio_check(0.3001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_negative_ratio_is_a_problem(self):
        result = neo_warmup_ratio_check(-0.01)
        self.assertFalse(result["ok"])
        self.assertIn("0.0〜0.3", result["problems"][0])

    # 値の問題: NaN は problems に入り、例外にはならないことを確認する

    def test_nan_becomes_problem(self):
        result = neo_warmup_ratio_check(float("nan"))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型エラー: bool と文字列は TypeError になることを確認する

    def test_bool_and_string_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_warmup_ratio_check(False)
        with self.assertRaises(TypeError):
            neo_warmup_ratio_check("0.1")


if __name__ == "__main__":
    unittest.main()
