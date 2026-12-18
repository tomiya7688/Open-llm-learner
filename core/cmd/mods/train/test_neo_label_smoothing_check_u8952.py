import unittest

from neo_label_smoothing_check_u8952 import label_smoothing_check


class LabelSmoothingCheckTest(unittest.TestCase):
    # 正常系: 範囲内の平滑化は ok になることを確認する

    def test_in_range_is_ok(self):
        self.assertEqual(label_smoothing_check(0.1), {"ok": True, "problems": []})

    # 範囲境界: 0.0 と 0.3 は含むことを確認する

    def test_boundaries_are_included(self):
        self.assertTrue(label_smoothing_check(0.0)["ok"])
        self.assertTrue(label_smoothing_check(0.3)["ok"])

    def test_outside_boundaries_reports_problem(self):
        self.assertEqual(
            label_smoothing_check(0.31),
            {"ok": False, "problems": ["平滑化が範囲外"]},
        )
        self.assertEqual(
            label_smoothing_check(-0.01),
            {"ok": False, "problems": ["平滑化が範囲外"]},
        )

    # 型エラー: bool と数値以外は TypeError になることを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            label_smoothing_check(False)
        with self.assertRaises(TypeError):
            label_smoothing_check("0.1")


if __name__ == "__main__":
    unittest.main()
