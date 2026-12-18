import unittest

from neo_sample_weight_check import sample_weight_check


class SampleWeightCheckTest(unittest.TestCase):
    # 正常系: 範囲内の重みは ok になることを確認する

    def test_in_range_is_ok(self):
        self.assertEqual(sample_weight_check(1.5), {"ok": True, "problems": []})

    # 範囲境界: 0 は含まず、10 は含むことを確認する

    def test_boundaries(self):
        self.assertFalse(sample_weight_check(0.0)["ok"])
        self.assertTrue(sample_weight_check(10.0)["ok"])
        self.assertFalse(sample_weight_check(10.0001)["ok"])
        self.assertTrue(sample_weight_check(1e-9)["ok"])

    def test_out_of_range_reports_problem(self):
        self.assertEqual(
            sample_weight_check(-1.0),
            {"ok": False, "problems": ["重みが範囲外"]},
        )

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            sample_weight_check(True)
        with self.assertRaises(TypeError):
            sample_weight_check("1.0")
        with self.assertRaises(TypeError):
            sample_weight_check(None)


if __name__ == "__main__":
    unittest.main()
