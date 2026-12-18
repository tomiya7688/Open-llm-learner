import unittest

from neo_holdout_ratio_check import neo_holdout_ratio_check


class NeoHoldoutRatioCheckTest(unittest.TestCase):
    # 正常系: 範囲の両端を含めて ok になることを確認する

    def test_ok_inside_range_and_at_bounds(self):
        self.assertEqual(neo_holdout_ratio_check(0.05), {"ok": True, "problems": []})
        self.assertEqual(neo_holdout_ratio_check(0.2), {"ok": True, "problems": []})
        self.assertEqual(neo_holdout_ratio_check(0.3), {"ok": True, "problems": []})

    # 拒否系: 範囲外は問題として返し、型違いは TypeError にすることを確認する

    def test_reports_outside_range(self):
        for ratio in [0.04, 0.31, 0.0, 1.0, -0.1, float("nan")]:
            with self.subTest(ratio=ratio):
                self.assertEqual(
                    neo_holdout_ratio_check(ratio),
                    {"ok": False, "problems": ["検証の割合が範囲外"]},
                )

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_holdout_ratio_check(True)
        with self.assertRaises(TypeError):
            neo_holdout_ratio_check("0.1")


if __name__ == "__main__":
    unittest.main()
